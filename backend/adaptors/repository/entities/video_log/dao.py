from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert

from adaptors.repository.entities.abstract_dao import AbstractDAO
from adaptors.repository.entities.market_bar.model import MarketBar


class MarketBarDAO(AbstractDAO):
    def get_latest_timestamp(self, symbol: str, bar_length: str) -> int:
        return (
            self._session.scalar(
                select(func.coalesce(func.max(MarketBar.timestamp), 0)).where(
                    MarketBar.symbol == symbol,
                    MarketBar.bar_length == bar_length,
                )
            )
            or 0
        )

    def bulk_insert(self, bars: list[dict]):
        stmt = insert(MarketBar).values(bars)
        stmt = stmt.on_conflict_do_nothing(constraint="uq_market_bar_key")
        self._session.execute(stmt)

    def get_all(self, symbol: str, bar_length: str) -> list[MarketBar]:
        return list(
            self._session.scalars(
                select(MarketBar)
                .where(
                    MarketBar.symbol == symbol,
                    MarketBar.bar_length == bar_length,
                )
                .order_by(MarketBar.timestamp)
            )
        )

    @staticmethod
    def to_epoch_ms(dt: datetime) -> int:
        # ensure UTC and convert to integer milliseconds
        return int(dt.astimezone(UTC).timestamp() * 1000)

    def get_all_by_symbol_and_time(
        self,
        symbol: str,
        bar_length: str,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
    ) -> list[MarketBar]:
        """
        Retrieve all MarketBar records for a given symbol and bar length
        within a specified time range. Defaults to the last 100 days.
        """

        # Default to last 100 days until now (UTC)
        now = datetime.now(UTC)

        if end_time is None:
            end_time = now
        if start_time is None:
            start_time = end_time - timedelta(days=100)

        start_ms = self.to_epoch_ms(start_time) if isinstance(start_time, datetime) else int(start_time)
        end_ms = self.to_epoch_ms(end_time) if isinstance(end_time, datetime) else int(end_time)

        stmt = (
            select(MarketBar)
            .where(
                MarketBar.symbol == symbol,
                MarketBar.bar_length == bar_length,
                MarketBar.timestamp.between(start_ms, end_ms),
            )
            .order_by(MarketBar.timestamp)
        )

        return list(self._session.scalars(stmt))

    def get_all_windowed(self, symbols: list[str], start: datetime, end: datetime) -> list[MarketBar]:
        start_ms = self._to_epoch_ms(start)
        end_ms = self._to_epoch_ms(end)

        stmt = select(MarketBar).where(
            MarketBar.symbol.in_(symbols),
            MarketBar.timestamp >= start_ms,
            MarketBar.timestamp <= end_ms,
        )
        return list(self._session.scalars(stmt))

    @staticmethod
    def _to_epoch_ms(dt: datetime) -> int:
        # Ensure tz-aware UTC
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=UTC)
        else:
            dt = dt.astimezone(UTC)
        return int(dt.timestamp() * 1000)
