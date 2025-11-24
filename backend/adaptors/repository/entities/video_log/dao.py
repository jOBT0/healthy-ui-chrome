from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from adaptors.repository.entities.video_log.model import VideoLog


class VideoLogDAO:
    def __init__(self, session: Session) -> None:
        self._session = session


    def create(
        self,
        *,
        user_id: str,
        youtube_url: str,
        timestamp: str,
    ) -> VideoLog:
        # TEMPORARY: session_id mirrors user_id for backward compatibility
        log = VideoLog(
            user_id=user_id,
            session_id=user_id,
            youtube_url=youtube_url,
            timestamp=timestamp,
        )
        self._session.add(log)
        self._session.commit()
        self._session.refresh(log)
        return log


    def list_for_user(self, user_id: str, limit: int | None = None) -> list[VideoLog]:
        stmt = (
            select(VideoLog)
            .where(VideoLog.user_id == user_id)
            .order_by(VideoLog.timestamp.desc())
        )
        if limit is not None and limit > 0:
            stmt = stmt.limit(limit)
        return list(self._session.scalars(stmt))


    def count_for_user(self, user_id: str) -> int:
        stmt = (
            select(func.count())
            .select_from(VideoLog)
            .where(VideoLog.user_id == user_id)
        )
        return self._session.scalar(stmt) or 0
