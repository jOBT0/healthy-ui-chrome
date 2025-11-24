from __future__ import annotations

from datetime import datetime, timezone

from adaptors.repository.engine import SessionLocal
from adaptors.repository.entities.user.model import User
from adaptors.repository.entities.video_log.dao import VideoLogDAO
from adaptors.repository.entities.video_log.model import VideoLog


def _utc_iso(dt: datetime | None = None) -> str:
    when = dt or datetime.now(timezone.utc)
    return when.astimezone(timezone.utc).isoformat()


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
    user_id: str,
    youtube_url: str,
    timestamp: datetime | str | None = None,
) -> VideoLog:
    if not isinstance(user_id, str):
        raise ValueError("user_id must be a non-empty string")

    if not _is_valid_url(youtube_url):
        raise ValueError("youtube_url must be an HTTP(S) URL")

    ts_value = _normalize_timestamp(timestamp)

    with SessionLocal() as session:
        if session.get(User, user_id) is None:
            raise ValueError("user_id not found")

        dao = VideoLogDAO(session)
        return dao.create(
            user_id=user_id,
            youtube_url=youtube_url,
            timestamp=ts_value,
        )


def list_video_logs(user_id: str, limit: int | None = None) -> list[VideoLog]:
    with SessionLocal() as session:
        dao = VideoLogDAO(session)
        return dao.list_for_user(user_id, limit=limit)


def count_video_logs(user_id: str) -> int:
    with SessionLocal() as session:
        dao = VideoLogDAO(session)
        return dao.count_for_user(user_id)

