from datetime import datetime, timezone

from sqlalchemy import BigInteger, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from adaptors.repository.base import Base


def _current_epoch_ms() -> int:
    """Return current UTC time in milliseconds."""
    now = datetime.now(timezone.utc)
    return int(now.timestamp() * 1000)


class User(Base):
    __tablename__ = "user"
    __table_args__ = (UniqueConstraint("id", name="uq_user_key"),)

    id: Mapped[str] = mapped_column(String(255), primary_key=True)

    timestamp: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True, default=_current_epoch_ms)
