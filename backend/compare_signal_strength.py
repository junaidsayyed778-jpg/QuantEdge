import os
import django
from contextlib import redirect_stdout
from io import StringIO

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.analysis_engine.services.backtesting import run_backtest

output = StringIO()

with redirect_stdout(output):
    result = run_backtest("RELIANCE", atr_multiplier=2.0)

trades = result["trades"]

groups = {
    "STRONG BEARISH": lambda s: s <= -60,
    "BEARISH": lambda s: -60 < s <= -20,
    "BULLISH": lambda s: 20 <= s < 60,
    "STRONG BULLISH": lambda s: s >= 60,
}

for name, condition in groups.items():
    selected = [
        trade for trade in trades
        if condition(float(trade["score"]))
    ]

    if not selected:
        continue

    wins = sum(trade["win"] for trade in selected)

    print({
        "signal_group": name,
        "trades": len(selected),
        "wins": wins,
        "win_rate": round(wins / len(selected) * 100, 2),
        "average_return": round(
            sum(t["net_return_pct"] for t in selected) / len(selected), 4
        ),
        "profit_factor": round(
            sum(t["net_return_pct"] for t in selected if t["net_return_pct"] > 0)
            / abs(sum(t["net_return_pct"] for t in selected if t["net_return_pct"] < 0)),
            4
        ) if any(t["net_return_pct"] < 0 for t in selected) else None,
    })