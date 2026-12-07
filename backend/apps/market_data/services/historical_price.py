#Fetch and store historical OHLCV

from decimal import Decimal

from django.db import transaction

from apps.market_data.models import Stock, HistoricalPrice
from apps.market_data.services.yahoo_finance import YahooFinanceClient

from apps.market_data.services.data_quality import (
    validate_historical_prices,
)


class HistoricalPriceService:

    def __init__(self):
        self.client = YahooFinanceClient()

    @transaction.atomic
    def sync_stock_history(
        self,
        symbol,
        period="1mo",
        interval="1d",
    ):
        # Find the stock in our database.
        stock = Stock.objects.get(
            symbol=symbol,
            exchange="NSE",
        )

        # Yahoo Finance uses .NS for NSE stocks.
        yahoo_symbol = f"{symbol}.NS"

        data = self.client.get_time_series(
            symbol=yahoo_symbol,
            period=period,
            interval=interval,
        )

        if data.empty:
            raise ValueError(
                f"No historical prices found for {symbol}."
            )

        # Prepare normalized data for validation.
        validation_data = data.rename(columns={
            "Open": "open",
            "High": "high",
            "Low": "low",
            "Close": "close",
            "Adj Close": "adjusted_close",
            "Volume": "volume",
        }).copy()

        validation_data["trading_date"] = data.index.date

        # Validate before creating database objects.
        quality_report = validate_historical_prices(
            validation_data
        )

        if not quality_report["is_valid"]:
            raise ValueError(
                f"Historical data validation failed: "
                f"{quality_report['errors']}"
            )

        # Build database records only after validation.
        price_objects = []

        for timestamp, row in data.iterrows():

            if "Adj Close" not in data.columns:
                raise ValueError(
                    "Yahoo Finance did not provide adjusted closing prices."
                )

            price_objects.append(
                HistoricalPrice(
                    stock=stock,
                    trading_date=timestamp.date(),
                    open=Decimal(str(row["Open"])),
                    high=Decimal(str(row["High"])),
                    low=Decimal(str(row["Low"])),
                    close=Decimal(str(row["Close"])),
                    adjusted_close=Decimal(
                        str(row["Adj Close"])
                    ),
                    volume=int(row["Volume"]),
                    data_source="Yahoo Finance",
                )
            )

        if not price_objects:
            raise ValueError(
                f"No historical prices found for {symbol}."
            )

        # Insert new records and update existing records.
        HistoricalPrice.objects.bulk_create(
            price_objects,
            batch_size=500,
            update_conflicts=True,
            unique_fields=["stock", "trading_date"],
            update_fields=[
                "open",
                "high",
                "low",
                "close",
                "adjusted_close",
                "volume",
                "data_source",
            ],
        )

        return {
            "symbol": symbol,
            "records_received": len(data),
            "records_synced": len(price_objects),
            "quality_report": quality_report,
        }