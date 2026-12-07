import os
import django
import io

from contextlib import redirect_stdout
from collections import defaultdict

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.analysis_engine.services.backtesting import run_backtest


SYMBOLS = [
    "RELIANCE",
    "TCS",
    "INFY",
    "HDFCBANK",
    "ICICIBANK",
]


def calculate_regime_metrics(trades):
    returns = [
        float(trade["net_return_pct"])
        for trade in trades
    ]

    wins = [r for r in returns if r > 0]
    losses = [r for r in returns if r < 0]

    gross_profit = sum(wins)
    gross_loss = abs(sum(losses))

    profit_factor = (
        gross_profit / gross_loss
        if gross_loss > 0
        else None
    )

    total_return = 1.0

    for r in returns:
        total_return *= 1 + (r / 100)

    total_return = (total_return - 1) * 100

    return {
        "trades": len(returns),
        "win_rate": round(
            len(wins) / len(returns) * 100, 2
        ) if returns else 0,
        "average_return": round(
            sum(returns) / len(returns), 4
        ) if returns else 0,
        "profit_factor": round(
            profit_factor, 4
        ) if profit_factor is not None else None,
        "total_return": round(total_return, 4),
    }


for symbol in SYMBOLS:

    print(f"\n{'=' * 65}")
    print(f"STOCK: {symbol}")
    print("=" * 65)

    # Suppress existing backtesting debug output.
    with redirect_stdout(io.StringIO()):
        result = run_backtest(symbol)

    grouped_trades = defaultdict(lambda: defaultdict(list))
    regime_trades = defaultdict(list)
    
    for trade in result["trades"]:
        regime = trade.get("market_regime", "unknown")
        signal = trade.get("signal", "unknown")
        
        grouped_trades[regime][signal].append(trade)
        regime_trades[regime].append(trade)
        
    for regime in ["bullish", "bearish", "sideways"]:
        print(f"\n{'_' * 50}")
        print(f"REGIME: {regime.upper()}")
        print("_" * 50)
        
        for signal, trades in grouped_trades[regime].items():
            
            metrics = calculate_regime_metrics(trades)
            
            print(f"\nsignal: {signal.upper()}")
            print(metrics)

    for regime in ["bullish", "bearish", "sideways"]:

        trades = regime_trades[regime]
        metrics = calculate_regime_metrics(trades)

        print(f"\n{regime.upper()} REGIME")
        print(metrics)