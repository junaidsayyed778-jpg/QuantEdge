def classify_market_regime(row):
    """
    Classify market conditions using trend indicators.

    Returns:
        bullish, bearish, or sideways
    """

    required = [
        "sma_20",
        "sma_50",
        "adx",
        "plus_di",
        "minus_di",
    ]

    if any(row.get(column) is None for column in required):
        return "sideways"

    values = [row[column] for column in required]

    if any(value != value for value in values):
        return "sideways"

    sma_20 = row["sma_20"]
    sma_50 = row["sma_50"]
    adx = row["adx"]
    plus_di = row["plus_di"]
    minus_di = row["minus_di"]

    if adx >= 25 and sma_20 > sma_50 and plus_di > minus_di:
        return "bullish"

    if adx >= 25 and sma_20 < sma_50 and minus_di > plus_di:
        return "bearish"

    return "sideways"