import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

import pandas as pd

from apps.analysis_engine.services.backtesting import (
    load_backtest_data,
    prepare_backtest_indicators,
)

from apps.analysis_engine.services.market_regime import (
    classify_market_regime,
)


SYMBOLS = [
    "RELIANCE",
    "TCS",
    "INFY",
    "HDFCBANK",
    "ICICIBANK",
]

HORIZONS = [5, 10, 20]


for symbol in SYMBOLS:

    print("\n" + "=" * 65)
    print(f"STOCK: {symbol}")
    print("=" * 65)

    prices = load_backtest_data(symbol)
    df = prepare_backtest_indicators(prices)

    # Classify every historical trading day.
    df["market_regime"] = df.apply(
        classify_market_regime,
        axis=1,
    )

    # Calculate future returns from each day's closing price.
    for horizon in HORIZONS:

        future_close = df["close"].shift(-horizon)

        df[f"forward_{horizon}d"] = (
            (future_close / df["close"]) - 1
        ) * 100

    print(f"Total candles: {len(df)}")
    print("\nOVERALL MARKET BASELINE")

    for horizon in HORIZONS:

        returns = df[f"forward_{horizon}d"].dropna()

        print(
            f"{horizon}-day | "
            f"Samples: {len(returns)} | "
            f"Mean: {returns.mean():.3f}% | "
            f"Median: {returns.median():.3f}% | "
            f"Positive: {(returns > 0).mean() * 100:.2f}%"
        )

    for regime in ["bullish", "bearish", "sideways"]:

        regime_df = df[df["market_regime"] == regime]

        print(f"\nREGIME: {regime.upper()}")
        print(f"Total classified days: {len(regime_df)}")

        for horizon in HORIZONS:

            returns = regime_df[
                f"forward_{horizon}d"
            ].dropna()

            if len(returns) == 0:
                continue

            print(
                f"{horizon}-day | "
                f"Samples: {len(returns)} | "
                f"Mean: {returns.mean():.3f}% | "
                f"Median: {returns.median():.3f}% | "
                f"Positive: {(returns > 0).mean() * 100:.2f}%"
            )