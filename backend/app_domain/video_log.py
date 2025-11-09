from __future__ import annotations

from datetime import datetime, timezone

from adaptors.repository.engine import SessionLocal
from adaptors.repository.entities.user.model import User
from adaptors.repository.entities.video_log.dao import VideoLogDAO
from adaptors.repository.entities.video_log.model import VideoLog


def _utc_iso(dt: datetime | None = None) -> str:
    when = dt or datetime.now(timezone.utc)
    return when.astimezone(timezone.utc).isoformat()


def _is_valid_session(session_id: str) -> bool:
    return isinstance(session_id, str) and session_id.isalnum()


def _is_valid_url(url: str) -> bool:
    return isinstance(url, str) and url.startswith(("http://", "https://"))


def _normalize_timestamp(timestamp: datetime | str | None) -> str:
    if timestamp is None:
        return _utc_iso()
    if isinstance(timestamp, datetime):
        return _utc_iso(timestamp)
    if isinstance(timestamp, str):
        try:
            parsed = datetime.fromisoformat(timestamp)
        except ValueError as exc:
            raise ValueError("timestamp must be an ISO 8601 string") from exc
        return _utc_iso(parsed)


def create_video_log_entry(
    *,
    session_id: str,
    youtube_url: str,
    timestamp: datetime | str | None = None,
) -> VideoLog:
    if not _is_valid_session(session_id):
        raise ValueError("session_id must be a non-empty alphanumeric string")

    if not _is_valid_url(youtube_url):
        raise ValueError("youtube_url must be an HTTP(S) URL")

    ts_value = _normalize_timestamp(timestamp)

    with SessionLocal() as session:
        if session.get(User, session_id) is None:
            raise ValueError("session_id not found")

        dao = VideoLogDAO(session)
        return dao.create(session_id=session_id, youtube_url=youtube_url, timestamp=ts_value)


def list_video_logs(session_id: str, limit: int | None = None) -> list[VideoLog]:
    if not _is_valid_session(session_id):
        raise ValueError("session_id must be a non-empty alphanumeric string")

    with SessionLocal() as session:
        dao = VideoLogDAO(session)
        return dao.list_for_session(session_id, limit=limit)


def count_video_logs(session_id: str) -> int:
    if not _is_valid_session(session_id):
        raise ValueError("session_id must be a non-empty alphanumeric string")

    with SessionLocal() as session:
        dao = VideoLogDAO(session)
        return dao.count_for_session(session_id)
