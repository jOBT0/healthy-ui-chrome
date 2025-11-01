from datetime import datetime, timezone

from sqlalchemy import String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from adaptors.repository.base import Base


def _current_iso_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


class User(Base):
    __tablename__ = "user"
    __table_args__ = (UniqueConstraint("id", name="uq_user_key"),)

    id: Mapped[str] = mapped_column(String(255), primary_key=True)

    timestamp: Mapped[str] = mapped_column(String(64), nullable=False, index=True, default=_current_iso_timestamp)
