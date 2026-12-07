import pandas as pd

from django.test import SimpleTestCase

from apps.market_data.services.data_quality import (
    validate_historical_prices,
)


class HistoricalPriceQualityTests(SimpleTestCase):

    def setUp(self):
        self.data = pd.DataFrame({
            "trading_date": pd.to_datetime([
                "2026-01-01",
                "2026-01-02",
                "2026-01-03",
            ]),
            "open": [100, 102, 103],
            "high": [105, 106, 108],
            "low": [98, 100, 101],
            "close": [103, 104, 107],
            "volume": [1000, 1200, 1500],
        })

    def test_valid_data_passes(self):
        result = validate_historical_prices(self.data)

        self.assertTrue(result["is_valid"])
        self.assertEqual(result["errors"], [])

    def test_invalid_ohlc_relationship_is_error(self):
        data = self.data.copy()
        data.loc[0, "high"] = 95

        result = validate_historical_prices(data)

        self.assertFalse(result["is_valid"])
        self.assertIn(
            "INVALID_OHLC",
            [error["code"] for error in result["errors"]],
        )

    def test_negative_volume_is_error(self):
        data = self.data.copy()
        data.loc[0, "volume"] = -100

        result = validate_historical_prices(data)

        self.assertIn(
            "NEGATIVE_VOLUME",
            [error["code"] for error in result["errors"]],
        )

    def test_zero_volume_is_warning(self):
        data = self.data.copy()
        data.loc[0, "volume"] = 0

        result = validate_historical_prices(data)

        self.assertIn(
            "ZERO_VOLUME",
            [warning["code"] for warning in result["warnings"]],
        )

    def test_duplicate_dates_are_error(self):
        data = self.data.copy()
        data.loc[1, "trading_date"] = data.loc[0, "trading_date"]

        result = validate_historical_prices(data)

        self.assertIn(
            "DUPLICATE_DATE",
            [error["code"] for error in result["errors"]],
        )

    def test_missing_values_are_error(self):
        data = self.data.copy()
        data.loc[0, "close"] = None

        result = validate_historical_prices(data)

        self.assertIn(
            "MISSING_VALUE",
            [error["code"] for error in result["errors"]],
        )

    def test_large_daily_movement_is_warning(self):
        data = self.data.copy()
        data.loc[1, "close"] = 120

        result = validate_historical_prices(data)

        self.assertIn(
            "LARGE_PRICE_MOVEMENT",
            [warning["code"] for warning in result["warnings"]],
        )

    def test_infinite_price_is_error(self):
        data = self.data.copy()
        data["close"] = data["close"].astype(float)
        data.loc[0, "close"] = float("inf")
        result = validate_historical_prices(data)

        self.assertIn(
            "INVALID_NUMERIC_VALUE",
            [error["code"] for error in result["errors"]],
        )

    def test_invalid_adjusted_close_is_error(self):
        data = self.data.copy()
        data["adjusted_close"] = [100, 0, 105]

        result = validate_historical_prices(data)

        self.assertIn(
            "INVALID_ADJUSTED_CLOSE",
            [error["code"] for error in result["errors"]],
        )

    def test_empty_dataset_is_error(self):
        data = self.data.iloc[0:0]

        result = validate_historical_prices(data)

        self.assertFalse(result["is_valid"])
        self.assertIn(
            "EMPTY_DATA",
            [error["code"] for error in result["errors"]],
        )

    def test_infinite_volume_is_error(self):
        data = self.data.copy()
        data["volume"] = data["volume"].astype(float)
        data.loc[0, "volume"] = float("inf")

        result = validate_historical_prices(data)

        self.assertIn(
            "INVALID_NUMERIC_VALUE",
            [error["code"] for error in result["errors"]],
        )

    def test_zero_price_is_error(self):
        data = self.data.copy()
        data.loc[0, "close"] = 0

        result = validate_historical_prices(data)

        self.assertIn(
            "INVALID_PRICE",
            [error["code"] for error in result["errors"]],
        )

    def test_flat_zero_volume_candle_is_warning(self):
        data = self.data.copy()
        data.loc[0, ["open", "high", "low", "close"]] = 100
        data.loc[0, "volume"] = 0

        result = validate_historical_prices(data)

        self.assertIn(
            "SUSPICIOUS_FLAT_CANDLE",
            [warning["code"] for warning in result["warnings"]],
        )
