import hashlib
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Header, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token
from app.api.deps import current_user
from app.models.user import User
from app.models.job import Job, JobLog
from app.schemas import RegisterRequest, TokenResponse, JobCreate, JobResponse, JobLogResponse, JobStatusUpdate

router = APIRouter()


@router.post("/auth/register", status_code=201)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email.lower()).first():
        raise HTTPException(409, "Email already registered")
    user = User(email=data.email.lower(), password_hash=hash_password(data.password))
    db.add(user); db.commit()
    return {"message": "Account created"}



@router.post("/jobs/", response_model=JobResponse, status_code=201)
def create_job(
    data: JobCreate,
    db: Session = Depends(get_db),
    user: User | None = Depends(current_user),
    idempotency_header: str | None = Header(
        default=None,
        alias="Idempotency-Key"
    )
):
    raw_key = idempotency_header or data.idempotency_key
    raw_key = raw_key.strip() if raw_key else None

    owner_id = user.id if user else None

    scoped_key = None

    if raw_key:
        scope = str(owner_id) if owner_id else "anonymous"
        scoped_key = hashlib.sha256(
            f"{scope}:{raw_key}".encode("utf-8")
        ).hexdigest()

        # Backward compatibility with previously stored raw keys.
        legacy = db.query(Job).filter(
            Job.idempotency_key == raw_key
        ).first()

        if legacy and legacy.owner_id == owner_id:
            return legacy

        # Check the new user-scoped key.
        existing = db.query(Job).filter(
            Job.idempotency_key == scoped_key
        ).first()

        if existing:
            return existing

    run_at = data.run_at or datetime.now(timezone.utc)

    job = Job(
        owner_id=owner_id,
        name=data.name,
        task_type=data.task_type,
        payload=data.payload,
        priority=data.priority,
        run_at=run_at,
        max_attempts=data.max_attempts,
        timeout_seconds=data.timeout_seconds,
        idempotency_key=scoped_key
    )

    try:
        db.add(job)
        db.flush()

        db.add(
            JobLog(
                job_id=job.id,
                message="Job accepted"
            )
        )

        db.commit()
        db.refresh(job)

        return job

    except IntegrityError:
        db.rollback()

        if scoped_key:
            existing = db.query(Job).filter(
                Job.idempotency_key == scoped_key
            ).first()

            if existing and existing.owner_id == owner_id:
                return existing

        raise HTTPException(
            status_code=409,
            detail="Duplicate job request or database constraint conflict"
        )


@router.get("/jobs/", response_model=list[JobResponse])
def list_jobs(limit: int = 50, offset: int = 0, db: Session = Depends(get_db),
              user: User | None = Depends(current_user)):
    query = db.query(Job)
    if user:
        query = query.filter(Job.owner_id == user.id)
    return query.order_by(Job.created_at.desc()).offset(offset).limit(min(limit, 200)).all()


@router.get("/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: UUID, db: Session = Depends(get_db),
            user: User | None = Depends(current_user)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job or (user and job.owner_id not in (None, user.id)):
        raise HTTPException(404, "Job not found")
    return job


@router.post("/jobs/{job_id}/cancel", response_model=JobResponse)
def cancel_job(job_id: UUID, db: Session = Depends(get_db),
               user: User | None = Depends(current_user)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job or (user and job.owner_id not in (None, user.id)):
        raise HTTPException(404, "Job not found")
    if job.status in ("queued", "scheduled", "retrying"):
        job.status = "cancelled"; job.finished_at = datetime.now(timezone.utc)
    elif job.status == "running":
        job.cancel_requested = True
    db.add(JobLog(job_id=job.id, message="Cancellation requested"))
    db.commit(); db.refresh(job)
    return job


@router.get("/jobs/{job_id}/logs", response_model=list[JobLogResponse])
def get_logs(job_id: UUID, db: Session = Depends(get_db),
             user: User | None = Depends(current_user)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job or (user and job.owner_id not in (None, user.id)):
        raise HTTPException(404, "Job not found")
    return db.query(JobLog).filter(JobLog.job_id == job_id).order_by(JobLog.created_at).all()


@router.patch("/jobs/{job_id}/status", response_model=JobResponse)
def update_job_status(job_id: UUID, data: JobStatusUpdate, db: Session = Depends(get_db),
                      user: User | None = Depends(current_user)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job or (user and job.owner_id not in (None, user.id)):
        raise HTTPException(404, "Job not found")
    # Manual transition endpoint is for local/admin testing; execution workers
    # normally own running/completed/failed transitions.
    job.status = data.status
    db.commit()
    db.refresh(job)
    return job

