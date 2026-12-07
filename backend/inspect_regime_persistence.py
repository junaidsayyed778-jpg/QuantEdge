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


for symbol in SYMBOLS:

    print("\n" + "=" * 60)
    print(f"STOCK: {symbol}")
    print("=" * 60)

    prices = load_backtest_data(symbol)
    df = prepare_backtest_indicators(prices)

    df["market_regime"] = df.apply(
        classify_market_regime,
        axis=1,
    )

    # Identify consecutive regime periods.
    df["regime_group"] = (
        df["market_regime"] != df["market_regime"].shift()
    ).cumsum()

    periods = (
        df.groupby(["regime_group", "market_regime"])
        .size()
        .reset_index(name="duration")
    )

    for regime in ["bullish", "bearish", "sideways"]:

        regime_periods = periods[
            periods["market_regime"] == regime
        ]

        if regime_periods.empty:
            continue

        durations = regime_periods["duration"]

        print(f"\n{regime.upper()}")

        print(f"Number of periods: {len(durations)}")
        print(f"Average duration: {durations.mean():.2f} days")
        print(f"Median duration: {durations.median():.2f} days")
        print(f"Maximum duration: {durations.max()} days")
        print(f"Minimum duration: {durations.min()} days")

    # Regime transitions.
    print("\nREGIME TRANSITIONS")

    transitions = (
        df["market_regime"]
        .shift()
        .astype("string")
        + " -> "
        + df["market_regime"].astype("string")
    )

    print(
        transitions[
            df["market_regime"] != df["market_regime"].shift()
        ].value_counts()
    )