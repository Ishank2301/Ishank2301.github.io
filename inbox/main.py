import hashlib
import os
import secrets
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

import psycopg
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

@asynccontextmanager
async def lifespan(app):
    setup()
    yield


app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
pages = "https://ishank2301.github.io"
app.add_middleware(CORSMiddleware, allow_origins=[pages], allow_methods=["POST"], allow_headers=["Content-Type"], expose_headers=["Retry-After"])


class Message(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    submission_id: str | None = Field(default=None, pattern=r"^[A-Za-z0-9_-]{43}$")
    name: str = Field(min_length=1, max_length=90)
    email: str = Field(max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    message: str = Field(min_length=1, max_length=3000)


class Withdrawal(BaseModel):
    receipt: str = Field(min_length=43, max_length=43)


def db():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=8, prepare_threshold=None)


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
        if not origin or origin not in (pages, "https://" + request.headers.get("host", ""), os.getenv("LOCAL_ORIGIN", "http://localhost:8000") if not os.getenv("VERCEL") else None):
            return Response(status_code=403)
        if not request.headers.get("content-type", "").startswith("application/json") or len(await request.body()) > 16384:
            return Response(status_code=413)
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    fields = {str(e["loc"][-1]) for e in exc.errors() if e["loc"]}
    return JSONResponse({"fields": sorted(fields & {"name", "email", "message"})}, status_code=422)


@app.exception_handler(psycopg.Error)
async def unavailable(request, exc):
    return JSONResponse({"detail": "Inbox temporarily unavailable"}, status_code=503)


@app.get("/api/health")
def health():
    with db() as conn:
        conn.execute("SELECT 1 FROM inbox LIMIT 1")
    return {"status": "ok", "database": "connected"}


@app.get("/api/maintenance")
def purge(request: Request):
    secret = os.getenv("CRON_SECRET", "")
    auth = request.headers.get("authorization", "")
    if not secret or not secrets.compare_digest(auth.encode(), ("Bearer " + secret).encode()):
        raise HTTPException(401, "Maintenance access required")
    with db() as conn:
        removed = conn.execute("DELETE FROM inbox WHERE sent_at < now() - interval '30 days'").rowcount
    return {"removed": removed}


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


@app.post("/api/contact")
def send(item: Message):
    # A random 256-bit retry token also authorizes withdrawal. Persist its digest only.
    token = item.submission_id or secrets.token_urlsafe(32)
    key = digest(token)
    with db() as conn:
        conn.execute("SELECT pg_advisory_xact_lock(502914)")
        row = conn.execute("SELECT name,email,message FROM inbox WHERE receipt=%s FOR UPDATE",
                           (key,)).fetchone()
        if row:
            if row != (item.name, item.email, item.message):
                raise HTTPException(409, "Submission already used")
            return {"receipt": token}
        total, personal, oldest, own = conn.execute("""
            SELECT COUNT(*), COUNT(*) FILTER (WHERE lower(email)=lower(%s)),
              EXTRACT(EPOCH FROM MIN(sent_at) + interval '1 hour' - now()),
              EXTRACT(EPOCH FROM (MIN(sent_at) FILTER (WHERE lower(email)=lower(%s))) + interval '1 hour' - now())
            FROM inbox WHERE sent_at > now() - interval '1 hour'
        """, (item.email, item.email)).fetchone()
        if total >= 60 or personal >= 4:
            wait = max(int(oldest) if total >= 60 else 0, int(own) if personal >= 4 else 0)
            raise HTTPException(429, "Please try again later.",
                                headers={"Retry-After": str(min(3600, wait + 1))})
        conn.execute("INSERT INTO inbox(receipt,name,email,message) VALUES(%s,%s,%s,%s)",
                     (key, item.name, item.email, item.message))
    return {"receipt": token}


@app.post("/api/withdraw")
def withdraw(item: Withdrawal):
    with db() as conn:
        removed = conn.execute("DELETE FROM inbox WHERE receipt=%s RETURNING 1", (digest(item.receipt),)).fetchone()
        if not removed:
            raise HTTPException(404, "Receipt not found")
    return {"removed": True}


app.mount("/", StaticFiles(directory=Path(__file__).parent / "web", html=True))
