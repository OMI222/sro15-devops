
import os
import logging
from contextlib import asynccontextmanager

import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Literal

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("requests-api")


def get_connection():
    return psycopg2.connect(
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        host=os.getenv("POSTGRES_HOST", "db"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        cursor_factory=RealDictCursor
    )


def init_db():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS requests (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(100) NOT NULL,
                    description TEXT NOT NULL,
                    status VARCHAR(30) DEFAULT 'new',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS request_history (
                    id SERIAL PRIMARY KEY,
                    request_id INTEGER REFERENCES requests(id),
                    old_status VARCHAR(30),
                    new_status VARCHAR(30),
                    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

    logger.info("Database initialized")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="User Request Management System",
    version="1.0.0",
    lifespan=lifespan
)


class RequestCreate(BaseModel):
    username: str
    description: str


class StatusUpdate(BaseModel):
    status: Literal["new", "in_progress", "completed"]


@app.get("/")
def home():
    return {"message": "Request Management System"}


@app.get("/health")
def health():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
        return {"status": "healthy"}
    except psycopg2.Error:
        logger.exception("Database unavailable")
        raise HTTPException(503, "Database unavailable")


@app.post("/requests", status_code=201)
def create_request(data: RequestCreate):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO requests (username, description)
                VALUES (%s, %s)
                RETURNING *
            """, (data.username, data.description))

            result = cur.fetchone()

    logger.info("Request created: %s", result["id"])
    return result


@app.get("/requests")
def get_requests():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM requests ORDER BY id")
            return cur.fetchall()


@app.get("/requests/{request_id}")
def get_request(request_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM requests WHERE id = %s",
                (request_id,)
            )
            result = cur.fetchone()

            if not result:
                raise HTTPException(404, "Request not found")

            return result


@app.patch("/requests/{request_id}/status")
def update_status(request_id: int, data: StatusUpdate):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM requests WHERE id = %s FOR UPDATE",
                (request_id,)
            )
            request = cur.fetchone()

            if not request:
                raise HTTPException(404, "Request not found")

            cur.execute("""
                UPDATE requests SET status = %s
                WHERE id = %s
                RETURNING *
            """, (data.status, request_id))

            result = cur.fetchone()

            cur.execute("""
                INSERT INTO request_history
                (request_id, old_status, new_status)
                VALUES (%s, %s, %s)
            """, (request_id, request["status"], data.status))

    logger.info("Request %s updated to %s", request_id, data.status)
    return result


@app.get("/requests/{request_id}/history")
def get_history(request_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id FROM requests WHERE id = %s",
                (request_id,)
            )
            if not cur.fetchone():
                raise HTTPException(404, "Request not found")

            cur.execute("""
                SELECT * FROM request_history
                WHERE request_id = %s
                ORDER BY id
            """, (request_id,))

            return cur.fetchall()
