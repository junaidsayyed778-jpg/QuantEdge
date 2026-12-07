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


REGIMES = ["bullish", "bearish", "sideways"]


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

    # Identify dates where the regime changes.
    previous_regime = df["market_regime"].shift(1)

    transitions = pd.crosstab(
        previous_regime,
        df["market_regime"],
    )

    transitions = transitions.reindex(
        index=REGIMES,
        columns=REGIMES,
        fill_value=0,
    )

    print("\nTRANSITION COUNTS")
    print(transitions)

    # Convert counts into row-wise probabilities.
    probabilities = transitions.div(
        transitions.sum(axis=1).replace(0, float("nan")),
        axis=0,
    ) * 100

    print("\nTRANSITION PROBABILITIES (%)")
    print(probabilities.round(2))

    # How frequently does the regime change?
    changes = (df["market_regime"] != previous_regime).sum() - 1

    print(f"\nTotal regime changes: {changes}")