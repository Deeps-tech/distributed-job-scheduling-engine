from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.routes import router
from app.core.config import settings
from app.core.database import Base, engine
from app.models import job  # register ORM table


@asynccontextmanager
async def lifespan(app: FastAPI):
    # For local MVP. Production should use Alembic migrations.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title=settings.APP_NAME, version="1.0.0", lifespan=lifespan)
app.include_router(router)


@app.get("/")
def root():
    return {"name": settings.APP_NAME, "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "healthy"}
