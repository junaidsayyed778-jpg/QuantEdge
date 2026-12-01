import os
import django
from contextlib import redirect_stdout
from io import StringIO

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.analysis_engine.services.backtesting import run_backtest

multipliers = [2.0, 2.5, 3.0]

print("\nATR MULTIPLIER COMPARISON")
print("=" * 75)

for multiplier in multipliers:
    output = StringIO()

    with redirect_stdout(output):
        result = run_backtest(
            "RELIANCE",
            atr_multiplier=multiplier,
        )

    metrics = result["metrics"]

    stop_losses = sum(
        trade["exit_reason"] == "stop_loss"
        for trade in result["trades"]
    )

    print({
        "ATR": multiplier,
        "trades": metrics["total_trades"],
        "win_rate": metrics["win_rate"],
        "profit_factor": metrics["profit_factor"],
        "total_return": metrics["total_return_pct"],
        "max_drawdown": metrics["max_drawdown_pct"],
        "stop_losses": stop_losses,
        "benchmark": result["benchmark"]["net_return_pct"],
    })