from datetime import date

from django.test import SimpleTestCase

from apps.analysis_engine.services.backtesting import (
    BacktestConfig,
    simulate_trade,
)
import pandas as pd

from apps.analysis_engine.services.backtesting import (
    calculate_buy_and_hold_benchmark,
)

from apps.analysis_engine.services.backtesting import (
    calculate_backtest_metrics,
)

class SimulateTradeTests(SimpleTestCase):

    def setUp(self):
        self.signal_date = date(2026, 1, 1)

        self.entry_row = {
            "trading_date": date(2026, 1, 2),
            "open": 100.0,
        }

        self.trade_rows = [
            {
                "trading_date": date(2026, 1, 2),
                "open": 100.0,
                "high": 103.0,
                "low": 96.0,
                "close": 104.0,
            }
        ]

        self.trade_rows = [
            {
                "trading_date": date(2026, 1, 2),
                "open": 100.0,
                "high": 112.0,
                "low": 95.0,
                "close": 110.0,
            }
        ]

    def test_bullish_trade_calculates_profit(self):
        result = simulate_trade(
            signal_date=self.signal_date,
            entry_row=self.entry_row,
            trade_rows=self.trade_rows,
            signal_results={"signal": "bullish", "overall_score": 45},
            atr_at_signal=5.0,
        )

        self.assertEqual(result["gross_return_pct"], 10.0)
        self.assertEqual(result["net_return_pct"], 9.9)
        self.assertTrue(result["win"])

    def test_bearish_trade_calculates_profit(self):
        trade_rows = [{
            "trading_date": date(2026, 1, 8),
            "open": 100.0,
            "high": 105.0,
            "low": 89.0,
            "close": 90.0,
        }]

        result = simulate_trade(
            signal_date=self.signal_date,
            entry_row=self.entry_row,
            trade_rows=trade_rows,
            signal_results={"signal": "bearish", "overall_score": -45},
            atr_at_signal=5.0,
        )

        self.assertEqual(result["gross_return_pct"], 10.0)
        self.assertEqual(result["net_return_pct"], 9.9)
        self.assertTrue(result["win"])

    def test_bullish_trade_calculates_loss(self):
        trade_rows = [{
            "trading_date": date(2026, 1, 8),
            "open": 100.0,
            "high": 101.0,
            "low": 89.0,
            "close": 90.0,
        }]

        result = simulate_trade(
            signal_date=self.signal_date,
            entry_row=self.entry_row,
            trade_rows=trade_rows,
            signal_results={"signal": "bullish", "overall_score": 45},
            atr_at_signal=10.0,
        )

        self.assertEqual(result["net_return_pct"], -10.1)
        self.assertFalse(result["win"])

    def test_neutral_signal_does_not_create_trade(self):
        result = simulate_trade(
            signal_date=self.signal_date,
            entry_row=self.entry_row,
            trade_rows=self.trade_rows,
            signal_results={"signal": "neutral", "overall_score": 5},
            atr_at_signal=5.0,
        )

        self.assertIsNone(result)

    def test_zero_entry_price_raises_error(self):
        entry = {**self.entry_row, "open": 0}

        with self.assertRaises(ValueError):
            simulate_trade(
                signal_date=self.signal_date,
                entry_row=entry,
                trade_rows=self.trade_rows,
                signal_results={"signal": "bullish", "overall_score": 45},
                atr_at_signal=5.0,
            )

    def test_zero_exit_price_raises_error(self):
        trade_rows = [{
            "trading_date": date(2026, 1, 8),
            "open": 100.0,
            "high": 105.0,
            "low": 95.0,
            "close": 0,
        }]

        with self.assertRaises(ValueError):
            simulate_trade(
                signal_date=self.signal_date,
                entry_row=self.entry_row,
                trade_rows=trade_rows,
                signal_results={"signal": "bullish", "overall_score": 45},
                atr_at_signal=5.0,
            )

class BacktestMetricsTests(SimpleTestCase):

    def test_calculates_trade_metrics(self):
        trades = [
            {"signal": "bullish", "net_return_pct": 10.0},
            {"signal": "bearish", "net_return_pct": -5.0},
            {"signal": "strong_bullish", "net_return_pct": 5.0},
        ]

        result = calculate_backtest_metrics(trades)

        self.assertEqual(result["total_trades"], 3)
        self.assertEqual(result["winning_trades"], 2)
        self.assertEqual(result["losing_trades"], 1)
        self.assertEqual(result["win_rate"], 66.67)
        self.assertEqual(result["average_return_pct"], 3.3333)
        self.assertEqual(result["average_win_pct"], 7.5)
        self.assertEqual(result["average_loss_pct"], -5.0)
        self.assertEqual(result["profit_factor"], 3.0)
        self.assertEqual(result["bullish_trades"], 2)
        self.assertEqual(result["bearish_trades"], 1)
        self.assertEqual(result["total_return_pct"], 9.725)
        self.assertEqual(result["max_drawdown_pct"], -5.0)

    def test_first_trade_loss_counts_towards_drawdown(self):
        trades = [
            {"signal": "bullish", "net_return_pct": -10.0},
            {"signal": "bullish", "net_return_pct": 5.0},
        ]

        result = calculate_backtest_metrics(trades)

        self.assertEqual(result["max_drawdown_pct"], -10.0)

    def test_empty_trades_return_zero_metrics(self):
        result = calculate_backtest_metrics([])

        self.assertEqual(result["total_trades"], 0)
        self.assertEqual(result["winning_trades"], 0)
        self.assertEqual(result["losing_trades"], 0)
        self.assertEqual(result["win_rate"], 0)
        self.assertEqual(result["total_return_pct"], 0)
        
class BuyAndHoldBenchmarkTests(SimpleTestCase):

    def test_calculates_benchmark_return(self):
        df = pd.DataFrame([
            {
                "trading_date": date(2026, 1, 1),
                "open": 100.0,
                "close": 105.0,
            },
            {
                "trading_date": date(2026, 1, 2),
                "open": 105.0,
                "close": 120.0,
            },
        ])

        result = calculate_buy_and_hold_benchmark(df)

        self.assertEqual(result["entry_price"], 100.0)
        self.assertEqual(result["exit_price"], 120.0)
        self.assertEqual(result["gross_return_pct"], 20.0)
        self.assertEqual(result["net_return_pct"], 19.9)

    def test_empty_dataframe_raises_error(self):
        df = pd.DataFrame()

        with self.assertRaises(ValueError):
            calculate_buy_and_hold_benchmark(df)

    def test_zero_entry_price_raises_error(self):
        df = pd.DataFrame([
            {
                "trading_date": date(2026, 1, 1),
                "open": 0,
                "close": 100,
            },
        ])

        with self.assertRaises(ValueError):
            calculate_buy_and_hold_benchmark(df)
            
class StopLossTests(SimpleTestCase):

    def setUp(self):
        self.signal_date = date(2026, 1, 1)

        self.entry_row = {
            "trading_date": date(2026, 1, 2),
            "open": 100.0,
        }

        self.trade_rows = [
            {
                "trading_date": date(2026, 1, 2),
                "open": 100.0,
                "high": 103.0,
                "low": 96.0,
                "close": 104.0,
            }
        ]

    def test_bullish_stop_loss_hit(self):
        trade_rows = [
            {
                "trading_date": date(2026, 1, 2),
                "open": 100.0,
                "high": 103.0,
                "low": 89.0,
                "close": 91.0,
            },
        ]

        result = simulate_trade(
            self.signal_date,
            self.entry_row,
            trade_rows,
            {"signal": "bullish", "overall_score": 45},
            atr_at_signal=5.0,
        )

        self.assertEqual(result["exit_price"], 90.0)
        self.assertEqual(result["exit_reason"], "stop_loss")

    def test_bearish_stop_loss_hit(self):
        trade_rows = [
            {
                "trading_date": date(2026, 1, 2),
                "open": 100.0,
                "high": 111.0,
                "low": 97.0,
                "close": 109.0,
            },
        ]

        result = simulate_trade(
            self.signal_date,
            self.entry_row,
            trade_rows,
            {"signal": "bearish", "overall_score": -45},
            atr_at_signal=5.0,
        )

        self.assertEqual(result["exit_price"], 110.0)
        self.assertEqual(result["exit_reason"], "stop_loss")

    def test_gap_through_stop_loss(self):
        trade_rows = [
            {
                "trading_date": date(2026, 1, 2),
                "open": 100.0,
                "high": 103.0,
                "low": 96.0,
                "close": 98.0,
            },
            {
                "trading_date": date(2026, 1, 5),
                "open": 85.0,
                "high": 88.0,
                "low": 82.0,
                "close": 86.0,
            },
        ]

        result = simulate_trade(
            self.signal_date,
            self.entry_row,
            trade_rows,
            {"signal": "bullish", "overall_score": 45},
            atr_at_signal=5.0,
        )

        self.assertEqual(result["exit_price"], 85.0)
        self.assertEqual(result["exit_reason"], "stop_loss")

    def test_stop_loss_not_hit(self):
        trade_rows = [
            {
                "trading_date": date(2026, 1, 2),
                "open": 100.0,
                "high": 105.0,
                "low": 96.0,
                "close": 104.0,
            },
            {
                "trading_date": date(2026, 1, 8),
                "open": 104.0,
                "high": 111.0,
                "low": 103.0,
                "close": 110.0,
            },
        ]

        result = simulate_trade(
            self.signal_date,
            self.entry_row,
            trade_rows,
            {"signal": "bullish", "overall_score": 45},
            atr_at_signal=5.0,
        )

        self.assertEqual(result["exit_price"], 110.0)
        self.assertEqual(result["exit_reason"], "holding_period")

    def test_custom_atr_multiplier_changes_stop_distance(self):
        trade_rows = [{
            "trading_date": date(2026, 1, 2),
            "open": 100.0,
            "high": 103.0,
            "low": 94.0,
            "close": 95.0,
        }]

        result = simulate_trade(
            self.signal_date,
            self.entry_row,
            trade_rows,
            {"signal": "bullish", "overall_score": 45},
            atr_at_signal=5.0,
            atr_multiplier=1.0,
        )

        self.assertEqual(result["stop_price"], 95.0)
        self.assertEqual(result["exit_reason"], "stop_loss")

    def test_zero_atr_multiplier_raises_error(self):
        with self.assertRaises(ValueError):
            simulate_trade(
                self.signal_date,
                self.entry_row,
                self.trade_rows,
                {"signal": "bullish", "overall_score": 45},
                atr_at_signal=5.0,
                atr_multiplier=0,
            )