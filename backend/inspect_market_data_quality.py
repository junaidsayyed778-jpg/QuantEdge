import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

import pandas as pd

from apps.analysis_engine.services.backtesting import (
    load_backtest_data,
)


SYMBOLS = [
    "RELIANCE",
    "TCS",
    "INFY",
    "HDFCBANK",
    "ICICIBANK",
]


for symbol in SYMBOLS:

    print("\n" + "=" * 65)
    print(f"STOCK: {symbol}")
    print("=" * 65)

    df = load_backtest_data(symbol)

    print(f"Total candles: {len(df)}")

    # Duplicate dates
    print(
        "Duplicate dates:",
        df["trading_date"].duplicated().sum()
    )

    # Missing values
    columns = ["open", "high", "low", "close", "volume"]

    print("\nMissing values:")
    print(df[columns].isnull().sum())

    # Invalid prices
    invalid_prices = (
        (df[["open", "high", "low", "close"]] <= 0)
        .any(axis=1)
    )

    print("\nInvalid price rows:", invalid_prices.sum())

    # OHLC consistency
    invalid_ohlc = (
        (df["high"] < df["low"])
        | (df["high"] < df["open"])
        | (df["high"] < df["close"])
        | (df["low"] > df["open"])
        | (df["low"] > df["close"])
    )

    print("Invalid OHLC rows:", invalid_ohlc.sum())

    # Volume validation
    print(
        "Zero volume rows:",
        (df["volume"] == 0).sum()
    )

    print(
        "Negative volume rows:",
        (df["volume"] < 0).sum()
    )

    # Daily close-to-close returns
    df["daily_return_pct"] = (
        df["close"].pct_change() * 100
    )

    abnormal = df[
        df["daily_return_pct"].abs() > 10
    ]

    print("\nDaily movements above 10%:")
    print(
        abnormal[
            ["trading_date", "close", "daily_return_pct"]
        ].to_string(index=False)
    )
    
        # Inspect zero-volume candles
    print("\nZero-volume candle details:")

    zero_volume = df[df["volume"] == 0]

    print(
        zero_volume[
            ["trading_date", "open", "high", "low", "close", "volume"]
        ].to_string(index=False)
    )

        # Inspect RELIANCE movement
    if symbol == "RELIANCE":

        print("\nRELIANCE candles around 2 November 2026:")

        target_date = pd.Timestamp("2026-11-02")

        dates = pd.to_datetime(df["trading_date"])

        nearby = df[
            (dates >= target_date - pd.Timedelta(days=5))
            & (dates <= target_date + pd.Timedelta(days=5))
        ]

        print(
            nearby[
                ["trading_date", "open", "high", "low", "close", "volume"]
            ].to_string(index=False)
        )