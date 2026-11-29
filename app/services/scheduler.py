import time
from datetime import datetime, timezone
from app.core.database import SessionLocal
from app.models.job import Job, JobLog
from app.services.queue import publish_job

POLL_SECONDS = 2


def schedule_once():
    now = datetime.now(timezone.utc)
    with SessionLocal() as db:
        due = (db.query(Job).filter(Job.status.in_(["queued", "scheduled", "retrying"]),
              Job.run_at <= now).order_by(Job.priority.desc(), Job.created_at.asc()).limit(100).with_for_update(skip_locked=True).all())
        for job in due:
            job.status = "dispatched"
            publish_job(str(job.id), job.priority)
            db.add(JobLog(job_id=job.id, message="Dispatched to Redis stream"))
        db.commit()


def main():
    print("Scheduler started; polling due jobs.")
    while True:
        try:
            schedule_once()
        except Exception as exc:
            print(f"Scheduler error: {exc}")
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
