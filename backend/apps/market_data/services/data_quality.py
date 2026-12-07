import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
    "trading_date",
    "open",
    "high",
    "low",
    "close",
    "volume",
]


def validate_historical_prices(data: pd.DataFrame) -> dict:
    """
    Validate historical OHLCV data.

    This function is read-only.
    It reports errors and warnings without modifying source data.
    """

    errors = []
    warnings = []

    def add_error(code, message, rows=None):
        errors.append({
            "code": code,
            "message": message,
            "rows": rows or [],
        })

    def add_warning(code, message, rows=None):
        warnings.append({
            "code": code,
            "message": message,
            "rows": rows or [],
        })

    # Empty dataset
    if data.empty:
        add_error("EMPTY_DATA", "Historical price dataset is empty.")
        return {
            "is_valid": False,
            "errors": errors,
            "warnings": warnings,
        }

    # Required columns
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in data.columns
    ]

    if missing_columns:
        add_error(
            "MISSING_COLUMNS",
            f"Missing required columns: {missing_columns}",
        )
        return {
            "is_valid": False,
            "errors": errors,
            "warnings": warnings,
        }

    df = data.copy()

    # Missing values
    missing_rows = df[
        REQUIRED_COLUMNS
    ].isnull().any(axis=1)

    if missing_rows.any():
        add_error(
            "MISSING_VALUE",
            "One or more required OHLCV values are missing.",
            missing_rows[missing_rows].index.tolist(),
        )

    # Duplicate trading dates
    duplicate_rows = df["trading_date"].duplicated(keep=False)

    if duplicate_rows.any():
        add_error(
            "DUPLICATE_DATE",
            "Duplicate trading dates detected.",
            df.index[duplicate_rows].tolist(),
        )

    # Convert numeric columns safely
    numeric_columns = [
        "open", "high", "low", "close", "volume"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    # Invalid numeric values
    # Invalid numeric and non-finite values
    invalid_numeric = (
        df[numeric_columns].isnull().any(axis=1)
        | ~np.isfinite(df[numeric_columns]).all(axis=1)
    )

    if invalid_numeric.any():
        add_error(
            "INVALID_NUMERIC_VALUE",
            "Non-numeric, infinite, or invalid numeric values detected.",
            df.index[invalid_numeric].tolist(),
        )

    # Optional adjusted-close validation
    if "adjusted_close" in df.columns:
        df["adjusted_close"] = pd.to_numeric(
            df["adjusted_close"],
            errors="coerce",
        )

        invalid_adjusted = (
            df["adjusted_close"].isnull()
            | ~np.isfinite(df["adjusted_close"])
            | (df["adjusted_close"] <= 0)
        )

        if invalid_adjusted.any():
            add_error(
                "INVALID_ADJUSTED_CLOSE",
                "Adjusted closing prices must be finite and greater than zero.",
                df.index[invalid_adjusted].tolist(),
            )

    # Positive price validation
    price_columns = ["open", "high", "low", "close"]

    invalid_prices = (
        (df[price_columns] <= 0).any(axis=1)
        & ~df[price_columns].isnull().any(axis=1)
    )

    if invalid_prices.any():
        add_error(
            "INVALID_PRICE",
            "OHLC prices must be greater than zero.",
            df.index[invalid_prices].tolist(),
        )

    # OHLC relationships
    invalid_ohlc = (
        (df["high"] < df["low"])
        | (df["high"] < df["open"])
        | (df["high"] < df["close"])
        | (df["low"] > df["open"])
        | (df["low"] > df["close"])
    )

    if invalid_ohlc.any():
        add_error(
            "INVALID_OHLC",
            "OHLC relationships are inconsistent.",
            df.index[invalid_ohlc].tolist(),
        )

    # Negative volume
    negative_volume = df["volume"] < 0

    if negative_volume.any():
        add_error(
            "NEGATIVE_VOLUME",
            "Negative trading volume detected.",
            df.index[negative_volume].tolist(),
        )

    # Zero volume
    zero_volume = df["volume"] == 0

    if zero_volume.any():
        add_warning(
            "ZERO_VOLUME",
            "Zero-volume trading candles detected.",
            df.index[zero_volume].tolist(),
        )

    # Flat candles with zero volume
    flat_candles = (
        (df["open"] == df["high"])
        & (df["high"] == df["low"])
        & (df["low"] == df["close"])
        & zero_volume
    )

    if flat_candles.any():
        add_warning(
            "SUSPICIOUS_FLAT_CANDLE",
            "Flat OHLC candles with zero volume detected.",
            df.index[flat_candles].tolist(),
        )

    # Large daily price movements (>10%)
    ordered = df.sort_values("trading_date").copy()

    previous_close = ordered["close"].shift(1)

    daily_returns = (
        (ordered["close"] - previous_close)
        / previous_close
    ) * 100

    large_movements = daily_returns.abs() > 10

    if large_movements.any():
        add_warning(
            "LARGE_PRICE_MOVEMENT",
            "Daily price movement greater than 10% detected.",
            ordered.index[large_movements].tolist(),
        )

    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "records_checked": len(df),
    }
