import yfinance as yf

SYMBOLS = [
    "RELIANCE.NS",
    "TCS.NS",
    "INFY.NS",
    "HDFCBANK.NS",
    "ICICIBANK.NS",
]

DATES = [
    "2025-03-18",
    "2026-01-15",
]

for symbol in SYMBOLS:

    print("\n", "=" * 60)
    print(symbol)

    data = yf.Ticker(symbol).history(
        start="2025-03-17",
        end="2026-01-17",
        auto_adjust=False,
        actions=True,
    )

    for date in DATES:

        target = data[
            data.index.strftime("%Y-%m-%d") == date
        ]

        print(f"\n{date}")

        if target.empty:
            print("No record returned")
        else:
            print(target.to_string())

        print("\n" + "=" * 65)
print("RELIANCE: NOVEMBER 2026 CORPORATE ACTION INSPECTION")
print("=" * 65)

ticker = yf.Ticker("RELIANCE.NS")

data = ticker.history(
    start="2026-10-28",
    end="2026-11-07",
    auto_adjust=False,
    actions=True,
)

print(data.to_string())

print("\nCorporate actions:")
print(ticker.actions)