from fastapi import FastAPI

from db import init_db
import models  # noqa: F401 - Import to register models with SQLModel

app = FastAPI(title="SQLite FastAPI App")


@app.on_event("startup")
def on_startup() -> None:
    """Create database tables on startup."""
    init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}



