from datetime import datetime, timezone
import uuid

from sqlalchemy import String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from adaptors.repository.base import Base


def _current_iso_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


class User(Base):
    __tablename__ = "user"
    __table_args__ = (
        UniqueConstraint("email", name="uq_user_email"),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    timestamp: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        index=True,
        default=_current_iso_timestamp,
    )

    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
