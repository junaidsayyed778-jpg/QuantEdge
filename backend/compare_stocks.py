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

print("\nQUANTEDGE MULTI-STOCK BACKTEST")
print("=" * 90)

for symbol in symbols:
    output = StringIO()

    try:
        with redirect_stdout(output):
            result = run_backtest(
                symbol,
                atr_multiplier=2.0,
            )

        metrics = result["metrics"]
        benchmark = result["benchmark"]

        trades = result["trades"]

        long_trades = [
            t for t in trades
            if t["signal"] in ("bullish", "strong_bullish")
        ]

        short_trades = [
            t for t in trades
            if t["signal"] in ("bearish", "strong_bearish")
        ]

        print(f"\n{symbol}")
        print("-" * 60)

        print({
            "trades": metrics["total_trades"],
            "win_rate": metrics["win_rate"],
            "profit_factor": metrics["profit_factor"],
            "average_return": metrics["average_return_pct"],
            "total_return": metrics["total_return_pct"],
            "max_drawdown": metrics["max_drawdown_pct"],
            "benchmark_return": benchmark["net_return_pct"],
            "long_trades": len(long_trades),
            "short_trades": len(short_trades),
        })

    except Exception as error:
        print(f"\n{symbol} FAILED: {error}")