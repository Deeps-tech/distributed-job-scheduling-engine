from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class JobCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    task_type: str = Field(default="echo", pattern="^(echo|sum|sleep|uppercase)$")
    payload: dict = Field(default_factory=dict)
    priority: int = Field(default=5, ge=1, le=10)
    run_at: datetime | None = None
    max_attempts: int = Field(default=4, ge=1, le=20)
    timeout_seconds: int = Field(default=300, ge=1, le=3600)
    idempotency_key: str | None = Field(default=None, max_length=180)


class JobStatusUpdate(BaseModel):
    status: str = Field(pattern="^(queued|running|completed|failed|cancelled)$")


class JobResponse(BaseModel):
    id: UUID
    name: str
    task_type: str
    payload: dict
    status: str
    priority: int
    run_at: datetime
    attempts: int
    max_attempts: int
    result: dict | None
    error: str | None
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    model_config = {"from_attributes": True}


class JobLogResponse(BaseModel):
    level: str
    message: str
    created_at: datetime
    model_config = {"from_attributes": True}
