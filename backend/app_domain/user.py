
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import MetaData, Table

from adaptors.repository.engine import SessionLocal
from adaptors.repository.entities.user.model import User


def _current_iso_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def _requires_explicit_value(column) -> bool:
    return (
        not column.nullable
        and column.default is None
        and column.server_default is None
        and not getattr(column, "autoincrement", False)
    )


def _build_user_insert_values(session, session_id: str, timestamp: str) -> tuple[Table, dict[str, str]]:
    """
    Build an INSERT payload that works with both the current lightweight schema
    (id, timestamp) and older local schemas that still require auth fields.
    """
    user_table = Table(User.__tablename__, MetaData(), autoload_with=session.get_bind())
    values: dict[str, str] = {"id": session_id, "timestamp": timestamp}

    email_column = user_table.columns.get("email")
    if email_column is not None and _requires_explicit_value(email_column):
        values["email"] = f"{session_id}@session.local"

    password_hash_column = user_table.columns.get("password_hash")
    if password_hash_column is not None and _requires_explicit_value(password_hash_column):
        values["password_hash"] = f"session:{session_id}"

    return user_table, values


def store_session_id(session_id: str) -> User:
    if not session_id or not session_id.isalnum():
        raise ValueError("session_id must be a non-empty alphanumeric string")

    timestamp = _current_iso_timestamp()

    with SessionLocal() as session:
        user = session.get(User, session_id)

        if user:
            user.timestamp = timestamp
        else:
            user_table, values = _build_user_insert_values(session, session_id, timestamp)
            session.execute(user_table.insert().values(**values))

        session.commit()

        user = session.get(User, session_id)
        if user is None:
            raise RuntimeError("session row was not found after insert")

        session.refresh(user)

        return user
