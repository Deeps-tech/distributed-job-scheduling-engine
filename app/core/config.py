from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Distributed Job Scheduling & Execution Engine"
    DATABASE_URL: str = "postgresql+psycopg://job_user:local_dev_password@localhost:5432/job_engine"
    REDIS_URL: str = "redis://localhost:6379/0"
    JWT_SECRET: str = "CHANGE_THIS_LOCAL_SECRET"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_MINUTES: int = 60
    STREAM_KEY: str = "jobs:ready"
    DEAD_STREAM_KEY: str = "jobs:dead"
    CONSUMER_GROUP: str = "job-workers"
    WORKER_NAME: str = "worker-local"
    MAX_ATTEMPTS: int = 4
    RETRY_BASE_SECONDS: int = 5
    DEFAULT_TIMEOUT_SECONDS: int = 300
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
