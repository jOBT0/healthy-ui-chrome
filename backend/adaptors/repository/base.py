from collections.abc import Generator

from sqlalchemy.orm import DeclarativeBase, Session

from adaptors.repository.engine import SessionLocal


class Base(DeclarativeBase):
    pass


# === Helpers ===
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
