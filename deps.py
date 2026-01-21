from typing import Generator

from sqlmodel import Session

from db import get_session


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency for database sessions."""
    yield from get_session()



