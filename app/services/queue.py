import json
from app.core.redis_client import redis_client
from app.core.config import settings


def ensure_group():
    try:
        redis_client.xgroup_create(settings.STREAM_KEY, settings.CONSUMER_GROUP, id="0", mkstream=True)
    except Exception as exc:
        if "BUSYGROUP" not in str(exc):
            raise


def publish_job(job_id: str, priority: int):
    redis_client.xadd(settings.STREAM_KEY, {"job_id": job_id, "priority": str(priority)})


def read_jobs(consumer: str, count: int = 5, block_ms: int = 5000):
    ensure_group()
    return redis_client.xreadgroup(settings.CONSUMER_GROUP, consumer,
        {settings.STREAM_KEY: ">"}, count=count, block=block_ms)


def ack(message_id: str):
    redis_client.xack(settings.STREAM_KEY, settings.CONSUMER_GROUP, message_id)


def dead_letter(job_id: str, reason: str):
    redis_client.xadd(settings.DEAD_STREAM_KEY, {"job_id": job_id, "reason": reason})
