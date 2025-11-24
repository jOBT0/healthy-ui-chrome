from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert

from adaptors.repository.entities.user.model import User


class UserDAO:
    def __init__(self, session):
        self._session = session

    def get_one_by_id(self, id: str) -> User | None:
        return self._session.scalar(
            select(User).where(User.id == id)
        )

    def get_user_by_email(self, email: str) -> User | None:
        return self._session.scalar(
            select(User).where(User.email == email)
        )

    def create_user(self, email, password_hash):
        new_user = User(
            email=email,
            password_hash=password_hash
        )
        self._session.add(new_user)
        self._session.commit()
        self._session.refresh(new_user)
        return new_user
