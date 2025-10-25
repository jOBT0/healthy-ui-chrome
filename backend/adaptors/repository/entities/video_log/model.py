from sqlalchemy import BigInteger, Float, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from adaptors.repository.base import Base


class VideoLog(Base):
    __tablename__ = "video_log"
    __table_args__ = (UniqueConstraint("youtube_id", name="uq_video_log_key"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    timestamp: Mapped[
        int] = mapped_column(BigInteger, nullable=False, index=True)

    youtube_id: Mapped[str] = mapped_column(String, index=True, nullable=False)
