from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from adaptors.repository.base import Base


def _default_id() -> str:
    return uuid4().hex


def _current_iso_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


class VideoLog(Base):
    __tablename__ = "video_log"

    id: Mapped[str] = mapped_column(String(255), primary_key=True, default=_default_id) # Legacy, might remove it if not needed.

    session_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)

    user_id: Mapped[str] = mapped_column(String(255), ForeignKey("user.id"), nullable=False, index=True)

    timestamp: Mapped[str] = mapped_column(String(64), nullable=False, index=True, default=_current_iso_timestamp)

    youtube_url: Mapped[str] = mapped_column(String(1024), nullable=False)
