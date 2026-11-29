import os, socket, time, traceback
from datetime import datetime, timedelta, timezone
from app.core.config import settings
from app.core.database import SessionLocal
from app.models.job import Job, JobLog
from app.services.queue import read_jobs, ack, dead_letter
from app.services.tasks import execute_task

CONSUMER = os.getenv("WORKER_NAME", f"{socket.gethostname()}-{os.getpid()}")


def process(job_id: str):
    with SessionLocal() as db:
        job = db.query(Job).filter(Job.id == job_id).with_for_update().first()
        if not job or job.status in ("completed", "failed", "cancelled"):
            return
        if job.cancel_requested:
            job.status = "cancelled"; job.finished_at = datetime.now(timezone.utc)
            db.add(JobLog(job_id=job.id, message="Cancelled before execution")); db.commit()
            return
        job.status = "running"; job.attempts += 1; job.started_at = datetime.now(timezone.utc)
        db.add(JobLog(job_id=job.id, message=f"Worker {CONSUMER} started attempt {job.attempts}"))
        db.commit()
        try:
            # The task handlers are bounded and allow-listed; hard process-level timeouts
            # should be added for untrusted/long-running task implementations.
            result = execute_task(job.task_type, job.payload)
            db.refresh(job)
            if job.cancel_requested:
                job.status = "cancelled"
            else:
                job.status = "completed"; job.result = result
            job.finished_at = datetime.now(timezone.utc)
            db.add(JobLog(job_id=job.id, message=f"Execution finished: {job.status}")); db.commit()
        except Exception as exc:
            db.refresh(job)
            job.error = str(exc)
            if job.attempts < job.max_attempts:
                delay = settings.RETRY_BASE_SECONDS * (2 ** (job.attempts - 1))
                job.status = "retrying"; job.run_at = datetime.now(timezone.utc) + timedelta(seconds=delay)
                db.add(JobLog(job_id=job.id, level="ERROR", message=f"Retry in {delay}s: {exc}"))
            else:
                job.status = "failed"; job.finished_at = datetime.now(timezone.utc)
                db.add(JobLog(job_id=job.id, level="ERROR", message=f"Attempts exhausted: {exc}"))
                dead_letter(job_id, str(exc))
            db.commit()


def main():
    print(f"Worker {CONSUMER} started.")
    while True:
        try:
            batches = read_jobs(CONSUMER)
            for _, messages in batches:
                for message_id, fields in messages:
                    try:
                        process(fields["job_id"])
                    except Exception:
                        traceback.print_exc()
                    finally:
                        ack(message_id)
        except Exception as exc:
            print(f"Worker loop error: {exc}")
            time.sleep(2)


if __name__ == "__main__":
    main()
