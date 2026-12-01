import os
import django
from contextlib import redirect_stdout
from io import StringIO

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.analysis_engine.services.backtesting import run_backtest

symbols = [
    "RELIANCE",
    "TCS",
    "INFY",
    "HDFCBANK",
    "ICICIBANK",
]

directions = {
    "LONG": ["bullish", "strong_bullish"],
    "SHORT": ["bearish", "strong_bearish"],
}

for symbol in symbols:

    output = StringIO()

    with redirect_stdout(output):
        result = run_backtest(symbol, atr_multiplier=2.0)

    print(f"\n{'=' * 60}")
    print(f"{symbol}")
    print("=" * 60)

    for direction, signals in directions.items():

        selected = [
            t for t in result["trades"]
            if t["signal"] in signals
        ]

        if not selected:
            continue

        wins = sum(t["win"] for t in selected)

        gross_profit = sum(
            t["net_return_pct"]
            for t in selected
            if t["net_return_pct"] > 0
        )

        gross_loss = abs(sum(
            t["net_return_pct"]
            for t in selected
            if t["net_return_pct"] < 0
        ))

        print({
            "direction": direction,
            "trades": len(selected),
            "win_rate": round(wins / len(selected) * 100, 2),
            "average_return": round(
                sum(t["net_return_pct"] for t in selected)
                / len(selected), 4
            ),
            "profit_factor": round(
                gross_profit / gross_loss, 4
            ) if gross_loss else None,
            "stop_losses": sum(
                t["exit_reason"] == "stop_loss"
                for t in selected
            ),
        })