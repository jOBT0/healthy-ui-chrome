from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from adaptors.repository.entities.video_log.model import VideoLog


class VideoLogDAO:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        *,
        session_id: str,
        youtube_url: str,
        timestamp: str,
    ) -> VideoLog:
        log = VideoLog(session_id=session_id, youtube_url=youtube_url, timestamp=timestamp)
        self._session.add(log)
        self._session.commit()
        self._session.refresh(log)
        return log

    def list_for_session(self, session_id: str) -> list[VideoLog]:
        stmt = (
            select(VideoLog)
            .where(VideoLog.session_id == session_id)
            .order_by(VideoLog.timestamp)
        )
        return list(self._session.scalars(stmt))
