import hashlib
import os
import secrets
from pathlib import Path

import psycopg
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
pages = "https://ishank2301.github.io"
app.add_middleware(CORSMiddleware, allow_origins=[pages], allow_methods=["POST"], allow_headers=["Content-Type"])


class Message(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    name: str = Field(min_length=1, max_length=90)
    email: str = Field(max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    message: str = Field(min_length=1, max_length=3000)


class Withdrawal(BaseModel):
    receipt: str = Field(min_length=43, max_length=43)


def db():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=8, prepare_threshold=None)


@app.on_event("startup")
def setup():
    with db() as conn:
        conn.execute("SELECT pg_advisory_xact_lock(502914)")
        conn.execute("""CREATE TABLE IF NOT EXISTS inbox (
          receipt text PRIMARY KEY, sent_at timestamptz NOT NULL DEFAULT now(),
          name text NOT NULL, email text NOT NULL, message text NOT NULL)""")
        conn.execute("CREATE INDEX IF NOT EXISTS inbox_time ON inbox(sent_at)")


@app.middleware("http")
async def limit(request: Request, call_next):
    if request.method == "POST":
        origin = request.headers.get("origin")
        if origin not in (pages, "https://" + request.headers.get("host", ""), "http://localhost:8000"):
            return Response(status_code=403)
        if not request.headers.get("content-type", "").startswith("application/json") or len(await request.body()) > 16384:
            return Response(status_code=413)
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/api/health")
def health():
    with db() as conn:
        conn.execute("DELETE FROM inbox WHERE sent_at < now() - interval '30 days'")
        conn.execute("SELECT 1 FROM inbox LIMIT 1")
    return {"status": "ok", "database": "connected"}


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


@app.post("/api/contact")
def send(item: Message):
    token = secrets.token_urlsafe(32)
    with db() as conn:
        conn.execute("SELECT pg_advisory_xact_lock(502914)")
        conn.execute("DELETE FROM inbox WHERE sent_at < now() - interval '30 days'")
        recent, personal = conn.execute("""SELECT COUNT(*), COUNT(*) FILTER (WHERE lower(email)=lower(%s))
             FROM inbox WHERE sent_at > now() - interval '1 hour'""", (item.email,)).fetchone()
        if recent >= 60 or personal >= 4:
            raise HTTPException(429, "Please try again later.")
        conn.execute("INSERT INTO inbox(receipt,name,email,message) VALUES(%s,%s,%s,%s)",
                     (digest(token), item.name, item.email, item.message))
    return {"receipt": token}


@app.post("/api/withdraw")
def withdraw(item: Withdrawal):
    with db() as conn:
        removed = conn.execute("DELETE FROM inbox WHERE receipt=%s RETURNING 1", (digest(item.receipt),)).fetchone()
        if not removed:
            raise HTTPException(404, "Receipt not found")
    return {"removed": True}


app.mount("/", StaticFiles(directory=Path(__file__).parent / "web", html=True))
