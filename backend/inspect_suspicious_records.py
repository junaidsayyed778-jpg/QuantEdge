import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from datetime import date
from apps.market_data.models import Stock, HistoricalPrice


SYMBOLS = [
    "RELIANCE",
    "TCS",
    "INFY",
    "HDFCBANK",
    "ICICIBANK",
]

DATES = [
    date(2025, 3, 18),
    date(2026, 1, 15),
]


for symbol in SYMBOLS:

    print("\n" + "=" * 65)
    print(f"STOCK: {symbol}")
    print("=" * 65)

    stock = Stock.objects.get(symbol=symbol, exchange="NSE")

    records = HistoricalPrice.objects.filter(
        stock=stock,
        trading_date__in=DATES,
    ).order_by("trading_date")

    for row in records:

        print({
            "date": row.trading_date,
            "open": row.open,
            "high": row.high,
            "low": row.low,
            "close": row.close,
            "adjusted_close": row.adjusted_close,
            "volume": row.volume,
            "data_source": row.data_source,
        })


print("\n" + "=" * 65)
print("RELIANCE: NOVEMBER 2026 PRICE RECORDS")
print("=" * 65)

stock = Stock.objects.get(symbol="RELIANCE", exchange="NSE")

records = HistoricalPrice.objects.filter(
    stock=stock,
    trading_date__range=(
        date(2026, 10, 28),
        date(2026, 11, 6),
    ),
).order_by("trading_date")

for row in records:

    print({
        "date": row.trading_date,
        "open": row.open,
        "high": row.high,
        "low": row.low,
        "close": row.close,
        "adjusted_close": row.adjusted_close,
        "volume": row.volume,
        "data_source": row.data_source,
    })