"""Basic recovery: return jobs marked running to retryable queue after stale age."""
from datetime import datetime, timedelta, timezone
from app.core.database import SessionLocal
from app.models.job import Job, JobLog


def recover(stale_minutes: int = 10):
    cutoff = datetime.now(timezone.utc) - timedelta(minutes=stale_minutes)
    with SessionLocal() as db:
        stuck = db.query(Job).filter(Job.status == "running", Job.updated_at < cutoff).all()
        for job in stuck:
            job.status = "retrying"
            job.run_at = datetime.now(timezone.utc)
            db.add(JobLog(job_id=job.id, level="WARNING", message="Recovered stale running job"))
        db.commit()
        print(f"Recovered {len(stuck)} stale jobs")


if __name__ == "__main__":
    recover()
