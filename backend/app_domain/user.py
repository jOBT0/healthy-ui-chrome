
from __future__ import annotations

from datetime import datetime, timezone

from adaptors.repository.engine import SessionLocal
from adaptors.repository.entities.user.model import User


def _epoch_millis() -> int:
    now = datetime.now(timezone.utc)
    return int(now.timestamp() * 1000)


def store_session_id(session_id: str) -> User:
    if not session_id or not session_id.isalnum():
        raise ValueError("session_id must be a non-empty alphanumeric string")

    timestamp = _epoch_millis()

    with SessionLocal() as session:
        user = session.get(User, session_id)

        if user:
            user.timestamp = timestamp
        else:
            user = User(id=session_id, timestamp=timestamp)
            session.add(user)

        session.commit()
        session.refresh(user)

        return user
