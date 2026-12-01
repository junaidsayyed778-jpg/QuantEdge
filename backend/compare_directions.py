import os
import django
from contextlib import redirect_stdout
from io import StringIO

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.analysis_engine.services.backtesting import run_backtest

for multiplier in [2.0, 2.5, 3.0]:

    output = StringIO()

    with redirect_stdout(output):
        result = run_backtest("RELIANCE", atr_multiplier=multiplier)

    trades = result["trades"]

    print(f"\nATR MULTIPLIER: {multiplier}")

    for direction, signals in {
        "LONG": ["bullish", "strong_bullish"],
        "SHORT": ["bearish", "strong_bearish"],
    }.items():

        selected = [t for t in trades if t["signal"] in signals]

        if not selected:
            continue

        wins = sum(t["win"] for t in selected)

        print({
            "direction": direction,
            "trades": len(selected),
            "wins": wins,
            "win_rate": round(wins / len(selected) * 100, 2),
            "average_return": round(
                sum(t["net_return_pct"] for t in selected) / len(selected), 4
            ),
            "stop_losses": sum(
                t["exit_reason"] == "stop_loss" for t in selected
            ),
        })