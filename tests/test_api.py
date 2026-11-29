import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.core.database import Base, get_db
from app.main import app
from app.models import Job, JobLog, User

engine_test = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestSession = sessionmaker(bind=engine_test, autoflush=False, autocommit=False)

@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine_test)
    def override_db():
        db = TestSession()
        try: yield db
        finally: db.close()
    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as c: yield c
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine_test)

def test_root_health(client):
    assert client.get("/").status_code == 200
    assert client.get("/health").json()["status"] == "healthy"

def test_job_lifecycle(client):
    response = client.post("/jobs/", json={"name":"test-job","task_type":"sum",
        "payload":{"values":[2,3,5]},"priority":8})
    assert response.status_code == 201
    job_id = response.json()["id"]
    assert client.get("/jobs/").status_code == 200
    assert client.get(f"/jobs/{job_id}").status_code == 200
    assert client.patch(f"/jobs/{job_id}/status", json={"status":"completed"}).status_code == 200
    assert client.post(f"/jobs/{job_id}/cancel").status_code == 200
    assert client.get(f"/jobs/{job_id}/logs").status_code == 200

def test_invalid_job_and_missing_id(client):
    assert client.post("/jobs/", json={"name":"","payload":{}}).status_code == 422
    assert client.get("/jobs/00000000-0000-0000-0000-000000000001").status_code == 404
