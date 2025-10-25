from sqlalchemy import BigInteger, Float, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from adaptors.repository.base import Base


class User(Base):
    __tablename__ = "user"
    __table_args__ = (UniqueConstraint("id", name="uq_user_key"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    timestamp: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
