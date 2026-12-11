"""Run against a migrated PostgreSQL database. Each test rolls back its transaction."""
from unittest import TestCase
from unittest.mock import patch
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import engine, get_db
from app.main import app
from app.models.job import Job, JobStatus


class JobApiTest(TestCase):
    def setUp(self):
        conn = engine.connect()
        tx = conn.begin()
        db = Session(bind=conn, join_transaction_mode="create_savepoint")
        app.dependency_overrides[get_db] = lambda: db
        self.db = db
        self.addCleanup(conn.close)
        self.addCleanup(tx.rollback)
        self.addCleanup(db.close)
        self.addCleanup(app.dependency_overrides.pop, get_db)
        self.enterContext(patch.object(settings, "registration_open", True))

    def account(self):
        client = self.enterContext(TestClient(app, base_url="https://testserver"))
        data = {"email": f"test-{uuid4().hex}@example.com", "password": uuid4().hex}
        self.assertEqual(client.post("/auth/register", json=data).status_code, 201)
        self.assertEqual(client.post("/auth/login", json=data).status_code, 200)
        self.assertEqual(client.get("/auth/me").json()["email"], data["email"])
        return client

    def test_private_jobs_and_limits(self):
        owner, peer = self.account(), self.account()
        body = {"prompt": "Illustrate a quadratic function", "difficulty": "beginner", "duration": "short"}
        self.enterContext(patch.object(settings, "active_job_limit", 1))
        response = owner.post("/jobs", json=body)
        self.assertEqual(response.status_code, 201)
        job_id = response.json()["id"]
        self.assertEqual(owner.post("/jobs", json=body).status_code, 429)
        path = f"/jobs/{job_id}"
        self.assertEqual(owner.get(path + "/video").status_code, 409)
        self.assertEqual(peer.get("/jobs").json(), [])
        for suffix in ("", "/events", "/video"):
            self.assertEqual(peer.get(path + suffix).status_code, 404)
        job = self.db.get(Job, UUID(job_id))
        job.status, job.video_key = JobStatus.DONE, f"jobs/{job_id}/video.mp4"
        self.db.commit()
        self.enterContext(patch.object(settings, "s3_public_endpoint_url", "https://demo.example.org"))
        video = owner.get(path + "/video", follow_redirects=False)
        self.assertEqual(video.status_code, 307)
        self.assertTrue(video.headers["location"].startswith("https://demo.example.org/"))
        self.assertIn("X-Amz-Signature=", video.headers["location"])
        self.enterContext(patch.object(settings, "daily_job_limit", 1))
        self.assertEqual(owner.post("/jobs", json=body).status_code, 429)
        self.assertEqual(owner.post("/auth/logout", json={}, headers={"Origin": "https://example.net"}).status_code, 403)
        self.assertEqual(owner.post("/auth/logout", json={}).status_code, 204)
        self.assertEqual(owner.get(path + "/video").status_code, 401)
