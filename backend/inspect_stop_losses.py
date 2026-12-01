import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()
import pandas as pd
from contextlib import redirect_stdout
from io import StringIO

from apps.analysis_engine.services.backtesting import (
    run_backtest,
    load_backtest_data,
)

f = StringIO()

with redirect_stdout(f):
    result = run_backtest("RELIANCE")

df = load_backtest_data("RELIANCE")
df["trading_date"] = pd.to_datetime(df["trading_date"])

print("\nPOST STOP-LOSS PRICE MOVEMENT")

for trade in result["trades"]:

    if trade["exit_reason"] != "stop_loss":
        continue

    matches = df.index[
        df["trading_date"] == pd.Timestamp(trade["exit_date"])
    ]

    if len(matches) == 0:
        continue

    position = matches[0]
    future = df.iloc[position + 1:position + 6]

    direction = 1 if "bullish" in trade["signal"] else -1
    base_price = trade["exit_price"]

    returns = []

    for _, row in future.iterrows():
        change = (float(row["close"]) / base_price - 1) * 100
        returns.append(round(direction * change, 2))

    print(
        trade["signal"],
        trade["exit_date"],
        "next 1-5 session returns:",
        returns,
    )