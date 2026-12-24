"""Tests for forecast.py — must stay in parity with index.html."""

import unittest

from forecast import (
    AMBER,
    OK,
    RED,
    days_of_stock,
    forecast_error,
    forecast_weeks,
    js_round,
    medicine_alert,
    reorder_quantity,
    stock_status,
    weighted_moving_average,
)


class TestWeightedMovingAverage(unittest.TestCase):
    def test_known_value(self):
        # weights 1..6: (3*1 + 5*2 + 2*3 + 8*4 + 7*5 + 4*6) / 21 = 110/21
        self.assertAlmostEqual(weighted_moving_average([3, 5, 2, 8, 7, 4]), 110 / 21)

    def test_uses_only_last_six(self):
        history = [100, 200, 300, 3, 5, 2, 8, 7, 4]
        self.assertAlmostEqual(weighted_moving_average(history), 110 / 21)

    def test_constant_history(self):
        self.assertAlmostEqual(weighted_moving_average([10] * 12), 10.0)

    def test_recent_weeks_count_more(self):
        # same mean, different order: the rising series must score higher
        rising = [1, 2, 3, 4, 5, 6]
        falling = [6, 5, 4, 3, 2, 1]
        self.assertGreater(weighted_moving_average(rising), weighted_moving_average(falling))


class TestForecastWeeks(unittest.TestCase):
    def test_blend_is_half_average_half_booked(self):
        history = [3, 5, 2, 8, 7, 4]  # wma = 110/21
        booked = [10, 20]
        result = forecast_weeks(history, booked)
        # round(0.5*110/21 + 0.5*10) = round(7.619) = 8
        self.assertEqual(result[0], 8)
        # round(0.5*110/21 + 0.5*20) = round(12.619) = 13
        self.assertEqual(result[1], 13)

    def test_one_forecast_per_booked_week(self):
        self.assertEqual(len(forecast_weeks([5] * 6, [1, 2, 3, 4])), 4)


class TestDaysOfStock(unittest.TestCase):
    def test_prototype_example(self):
        # TLD at the rural clinic: stock 95, next week 55 packs -> 12 days
        self.assertEqual(days_of_stock(95, 0, [55, 55, 55, 55]), 12)

    def test_includes_stock_already_ordered(self):
        self.assertEqual(days_of_stock(10, 10, [14, 14, 14, 14]), 10)

    def test_floors_partial_days(self):
        # 20 packs at 3/day = 6.67 -> 6 whole days
        self.assertEqual(days_of_stock(20, 0, [21, 21, 21, 21]), 6)


class TestStockStatus(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(stock_status(0), (RED, "Order now"))
        self.assertEqual(stock_status(13), (RED, "Order now"))
        self.assertEqual(stock_status(14), (AMBER, "Order soon"))
        self.assertEqual(stock_status(27), (AMBER, "Order soon"))
        self.assertEqual(stock_status(28), (OK, "Enough stock"))


class TestReorderQuantity(unittest.TestCase):
    def test_rounds_up_to_packs_of_ten(self):
        # 1.5 * 100 - 95 = 55 -> 60 packs
        self.assertEqual(reorder_quantity([25, 25, 25, 25], 95, 0), 60)

    def test_exact_multiple_is_not_rounded_up(self):
        # 1.5 * 100 - 100 = 50 -> 50 packs
        self.assertEqual(reorder_quantity([25, 25, 25, 25], 100, 0), 50)

    def test_never_negative(self):
        self.assertEqual(reorder_quantity([10, 10, 10, 10], 400, 0), 0)

    def test_counts_stock_already_ordered(self):
        # 1.5 * 100 - 95 - 55 = 0
        self.assertEqual(reorder_quantity([25, 25, 25, 25], 95, 55), 0)


class TestForecastError(unittest.TestCase):
    def test_zero_when_history_is_flat(self):
        self.assertAlmostEqual(forecast_error([10] * 12), 0.0)

    def test_known_value(self):
        # wma of first 8 = 204/36 = 5.6667; last 4 are all 10
        # mape = |10 - 5.6667| / 10 = 0.43333
        history = [1, 2, 3, 4, 5, 6, 7, 8, 10, 10, 10, 10]
        self.assertAlmostEqual(forecast_error(history), 13 / 30)


class TestJsRound(unittest.TestCase):
    def test_rounds_half_up_like_javascript(self):
        self.assertEqual(js_round(2.5), 3)
        self.assertEqual(js_round(3.5), 4)
        self.assertEqual(js_round(-2.5), -2)

    def test_plain_values(self):
        self.assertEqual(js_round(7.2), 7)
        self.assertEqual(js_round(7.7), 8)


class TestMedicineAlert(unittest.TestCase):
    def test_red_medicine(self):
        alert = medicine_alert(stock=95, ordered=0, history=[55] * 12, booked=[55, 55, 55, 55])
        self.assertEqual(alert["days"], 12)
        self.assertEqual(alert["level"], RED)
        self.assertEqual(alert["label"], "Order now")
        # 1.5 * 220 - 95 = 235 -> 240 packs
        self.assertEqual(alert["reorder"], 240)
        self.assertEqual(alert["lead_days"], 10)

    def test_healthy_medicine(self):
        alert = medicine_alert(stock=400, ordered=0, history=[30] * 12, booked=[30, 30, 30, 30])
        self.assertEqual(alert["level"], OK)
        self.assertEqual(alert["label"], "Enough stock")
        self.assertEqual(alert["reorder"], 0)


if __name__ == "__main__":
    unittest.main()