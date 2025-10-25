from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert

from adaptors.repository.entities.abstract_dao import AbstractDAO
from adaptors.repository.entities.market_bar.model import MarketBar


class UserDAO(AbstractDAO):

    def get_one_by_id(self, id: str) -> list[MarketBar]:
        return list(
            self._session.scalars(
                select(User)
                .where(
                    User.id == id,
                )
                .order_by(User.timestamp)
            )
        )

