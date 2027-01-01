"""Exercise only an isolated PostgreSQL database. Run from the inbox directory."""
import os
import secrets
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient
import psycopg

from main import app, db


class InboxTest(TestCase):
    def test_retry_limits_and_retention(self):
        schema = "test_" + secrets.token_hex(8)
        conn = os.environ["TEST_DATABASE_URL"]
        cron = secrets.token_urlsafe(32)
        with psycopg.connect(conn, autocommit=True) as admin:
            admin.execute("CREATE SCHEMA " + schema)
            self.addCleanup(self.drop_schema, conn, schema)
        isolated = psycopg.conninfo.make_conninfo(conn, options="-csearch_path=" + schema)
        with patch.dict(os.environ, DATABASE_URL=isolated, CRON_SECRET=cron), TestClient(app) as c:
            c.headers.update({"Origin": "http://localhost:8000"})
            token = secrets.token_urlsafe(32)
            msg = dict(name="QA", email="qa@example.invalid", message="Trial", submission_id=token)
            self.assertEqual(c.post("/api/contact", json=msg).status_code, 200)
            self.assertEqual(c.post("/api/contact", json=msg).json(), {"receipt": token})
            self.assertEqual(c.post("/api/contact", json=dict(msg, name="Different")).status_code, 409)
            self.assertEqual(c.post("/api/contact", json=dict(msg, email="broken")).status_code, 422)
            with db() as sql:
                self.assertEqual(sql.execute("SELECT COUNT(*) FROM inbox").fetchone()[0], 1)
            for _ in range(3):
                self.assertEqual(c.post("/api/contact", json=dict(msg, submission_id=None)).status_code, 200)
            limited = c.post("/api/contact", json=dict(msg, submission_id=None))
            self.assertEqual(limited.status_code, 429)
            self.assertTrue(1 <= int(limited.headers["Retry-After"]) <= 3600)
            self.assertEqual(c.post("/api/contact", json=msg).status_code, 200)
            self.assertEqual(c.post("/api/withdraw", json={"receipt": token}).status_code, 200)
            self.assertEqual(c.post("/api/withdraw", json={"receipt": token}).status_code, 404)
            with db() as sql:
                self.assertEqual(sql.execute("SELECT COUNT(*) FROM inbox").fetchone()[0], 3)
                sql.execute("UPDATE inbox SET sent_at=now()-interval '31 days'")
            self.assertEqual(c.get("/api/health").status_code, 200)
            self.assertEqual(c.get("/api/maintenance").status_code, 401)
            c.headers.update({"Authorization": "Bearer " + cron})
            self.assertEqual(c.get("/api/maintenance").json(), {"removed": 3})
            self.assertEqual(c.get("/api/maintenance").json(), {"removed": 0})

    @staticmethod
    def drop_schema(conn, schema):
        with psycopg.connect(conn) as admin:
            admin.execute("DROP SCHEMA " + schema + " CASCADE")
