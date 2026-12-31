from decimal import Decimal

from django.test import SimpleTestCase
from django.urls import reverse

from .calculator import BASE_ASSUMPTIONS, estimate_pilot


class CalculatorTests(SimpleTestCase):
    def test_base_case(self):
        response = self.client.get(reverse("calculator"))
        self.assertContains(response, "$2,400")
        self.assertContains(response, "1,200")
        self.assertContains(response, "10 months")

    def test_more_exceptions_change_the_estimate(self):
        response = self.client.get(reverse("calculator"), {"scenario": "more-review"})
        self.assertContains(response, "−$19,200")
        self.assertContains(response, "No payback")

    def test_custom_input(self):
        response = self.client.get(reverse("calculator"), {**BASE_ASSUMPTIONS, "value_rate": 85})
        self.assertContains(response, "$15,900")

    def test_invalid_input_hides_the_estimate(self):
        response = self.client.get(reverse("calculator"), {**BASE_ASSUMPTIONS, "escalation_rate": 101})
        self.assertContains(response, "Check the highlighted assumptions")
        self.assertNotContains(response, "Net value after setup and running costs")


class EconomicsTests(SimpleTestCase):
    def test_documented_base_case(self):
        result = estimate_pilot(BASE_ASSUMPTIONS)
        self.assertEqual(result["staff_hours"], 1200)
        self.assertEqual(result["gross_value"], 32400)
        self.assertEqual(result["net_value"], 2400)
        self.assertEqual(result["payback_months"], 10)
        self.assertEqual(round(result["break_even_rate"], 1), Decimal("55.6"))

    def test_extra_work_is_charged_even_if_reuse_is_zero(self):
        result = estimate_pilot({**BASE_ASSUMPTIONS, "escalation_rate": 100, "value_rate": 0})
        self.assertTrue(result["adds_staff_time"])
        self.assertEqual(result["staff_hours"], 1200)
        self.assertEqual(result["net_value"], -84000)
        self.assertIsNone(result["break_even_rate"])
        self.assertIsNone(result["payback_months"])

    def test_no_time_saved(self):
        result = estimate_pilot({**BASE_ASSUMPTIONS, "assisted_minutes": 6})
        self.assertEqual(result["net_value"], -30000)
        self.assertIsNone(result["break_even_rate"])
        self.assertIsNone(result["payback_months"])

    def test_operating_cost_consumes_all_recurring_value(self):
        result = estimate_pilot({**BASE_ASSUMPTIONS, "annual_cost": 32400})
        self.assertIsNone(result["payback_months"])
        self.assertEqual(result["net_value"], -12000)

    def test_high_exception_rate_makes_first_year_break_even_impossible(self):
        result = estimate_pilot({**BASE_ASSUMPTIONS, "escalation_rate": 50})
        self.assertGreater(result["break_even_rate"], 100)
        self.assertEqual(result["net_value"], -19200)

    def test_reuse_scenario_payback(self):
        result = estimate_pilot({**BASE_ASSUMPTIONS, "value_rate": 85})
        self.assertEqual(result["net_value"], 15900)
        self.assertEqual(round(result["payback_months"], 1), Decimal("5.2"))
