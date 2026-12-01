from django.test import SimpleTestCase

from apps.analysis_engine.services.market_regime import (
    classify_market_regime,
)


class MarketRegimeTests(SimpleTestCase):

    def test_bullish_regime(self):
        row = {
            "sma_20": 150,
            "sma_50": 140,
            "adx": 30,
            "plus_di": 35,
            "minus_di": 15,
        }

        self.assertEqual(
            classify_market_regime(row),
            "bullish",
        )

    def test_bearish_regime(self):
        row = {
            "sma_20": 130,
            "sma_50": 140,
            "adx": 32,
            "plus_di": 12,
            "minus_di": 30,
        }

        self.assertEqual(
            classify_market_regime(row),
            "bearish",
        )

    def test_sideways_when_trend_is_weak(self):
        row = {
            "sma_20": 150,
            "sma_50": 140,
            "adx": 15,
            "plus_di": 35,
            "minus_di": 15,
        }

        self.assertEqual(
            classify_market_regime(row),
            "sideways",
        )

    def test_sideways_when_indicators_conflict(self):
        row = {
            "sma_20": 150,
            "sma_50": 140,
            "adx": 30,
            "plus_di": 15,
            "minus_di": 35,
        }

        self.assertEqual(
            classify_market_regime(row),
            "sideways",
        )

    def test_missing_indicator(self):
        row = {
            "sma_20": 150,
            "sma_50": 140,
            "adx": None,
            "plus_di": 35,
            "minus_di": 15,
        }

        self.assertEqual(
            classify_market_regime(row),
            "sideways",
        )