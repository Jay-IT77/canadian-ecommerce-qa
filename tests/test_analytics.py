"""
TEST SUITE 3: Analytics & Business Logic Validation
Validates business rules, KPIs, and revenue calculations.
"""

import pytest
import pandas as pd
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


class TestRevenueAnalytics:

    def test_total_revenue_is_positive(self, source_orders):
        """Total revenue across all completed orders must be positive."""
        completed = source_orders[source_orders["status"] == "completed"]
        total_revenue = completed["total_cad"].sum()
        assert total_revenue > 0, f"Total revenue is not positive: {total_revenue}"

    def test_each_province_has_orders(self, source_orders):
        """All 6 Canadian provinces must have at least 1 order."""
        expected_provinces = {"ON", "BC", "AB", "QC", "NS", "MB"}
        actual_provinces = set(source_orders["province"].unique())
        missing = expected_provinces - actual_provinces
        assert not missing, f"Missing orders from provinces: {missing}"

    def test_all_provinces_generate_revenue(self, source_orders):
        """All 6 Canadian provinces must generate positive revenue."""
        expected_provinces = {"ON", "BC", "AB", "QC", "NS", "MB"}
        completed = source_orders[source_orders["status"] == "completed"]
        province_revenue = completed.groupby("province")["total_cad"].sum()
        for province in expected_provinces:
            assert province in province_revenue.index, f"Province {province} has no completed orders"
            assert province_revenue[province] > 0, f"Province {province} has zero revenue"

    def test_average_order_value_is_reasonable(self, source_orders):
        """Average order value should be between $20 and $2000 CAD."""
        avg = source_orders["total_cad"].mean()
        assert 20 <= avg <= 2000, f"Average order value seems wrong: ${avg:.2f} CAD"

    def test_electronics_category_exists(self, source_orders):
        """Electronics category must exist in product data."""
        categories = source_orders["category"].unique()
        assert "Electronics" in categories, f"Electronics not found. Got: {categories}"

    @pytest.mark.parametrize("status", ["completed", "returned", "pending"])
    def test_order_statuses_are_valid(self, source_orders, status):
        """All order statuses must be from the approved list."""
        valid_statuses = {"completed", "returned", "pending", "cancelled", "shipped"}
        actual = set(source_orders["status"].unique())
        invalid = actual - valid_statuses
        assert not invalid, f"Invalid order statuses found: {invalid}"


class TestDataIntegrity:

    def test_unit_prices_are_positive(self, source_orders):
        """All unit prices must be greater than zero."""
        invalid = source_orders[source_orders["unit_price_cad"] <= 0]
        assert len(invalid) == 0, f"{len(invalid)} orders have non-positive unit prices"

    def test_order_ids_are_unique_in_source(self, source_orders):
        """Order IDs must be unique in clean source data."""
        dupes = source_orders[source_orders.duplicated(subset=["order_id"])]
        assert len(dupes) == 0, f"{len(dupes)} duplicate order IDs in source"

    def test_customer_ids_reference_known_customers(self, source_orders):
        """All customer IDs must start with 'C' and be numeric after prefix."""
        invalid = source_orders[~source_orders["customer_id"].str.match(r"^C\d+$")]
        assert len(invalid) == 0, f"Invalid customer IDs: {invalid['customer_id'].tolist()}"

    def test_product_ids_follow_naming_convention(self, source_orders):
        """Product IDs must follow P### format."""
        invalid = source_orders[~source_orders["product_id"].str.match(r"^P\d{3}$")]
        assert len(invalid) == 0, f"Invalid product IDs: {invalid['product_id'].tolist()}"

    def test_subtotal_equals_price_times_quantity(self, source_orders):
        """Subtotal must equal unit_price * quantity for each order."""
        errors = []
        for _, row in source_orders.iterrows():
            expected = round(row["unit_price_cad"] * row["quantity"], 2)
            actual = round(row["subtotal_cad"], 2)
            if abs(expected - actual) > 0.02:
                errors.append({"order_id": row["order_id"], "expected": expected, "actual": actual})
        assert not errors, f"{len(errors)} subtotal calculation errors found: {errors[:3]}"


class TestJiraDefectLog:
    """
    Simulates Jira-style defect verification tests.
    These tests verify that known P1/P2 defects are detectable by the framework.
    In a real project, these would link to Jira ticket IDs.
    """

    def test_jira_defect_001_duplicates_detectable(self, raw_orders):
        """
        JIRA-001 | P1 | Duplicate Order IDs
        Verify: Framework correctly identifies duplicate records.
        """
        dupes = raw_orders[raw_orders.duplicated(subset=["order_id"], keep=False)]
        assert len(dupes) > 0, "JIRA-001: Test setup error — duplicates should exist in raw data"

    def test_jira_defect_002_nulls_detectable(self, raw_orders):
        """
        JIRA-002 | P1 | Null Customer Names
        Verify: Framework correctly identifies null fields.
        """
        nulls = raw_orders[raw_orders["customer_name"].isnull()]
        assert len(nulls) > 0, "JIRA-002: Test setup error — nulls should exist in raw data"

    def test_jira_defect_003_tax_errors_detectable(self, raw_orders):
        """
        JIRA-003 | P1 | Incorrect Tax Calculations
        Verify: Framework catches province tax rate mismatches.
        """
        from utils.data_validator import check_tax_calculations
        result = check_tax_calculations(raw_orders)
        assert not result["passed"], "JIRA-003: Tax errors should be detectable in raw data"

    def test_jira_defect_004_negative_qty_detectable(self, raw_orders):
        """
        JIRA-004 | P2 | Negative Quantities
        Verify: Framework catches negative quantity values.
        """
        negatives = raw_orders[raw_orders["quantity"] <= 0]
        assert len(negatives) > 0, "JIRA-004: Negative quantities should exist in raw data"

    def test_jira_defect_005_future_dates_detectable(self, raw_orders):
        """
        JIRA-005 | P2 | Future Order Dates
        Verify: Framework catches dates beyond today.
        """
        raw_copy = raw_orders.copy()
        raw_copy["order_date"] = pd.to_datetime(raw_copy["order_date"], errors="coerce")
        future = raw_copy[raw_copy["order_date"] > datetime.today()]
        assert len(future) > 0, "JIRA-005: Future dates should exist in raw data"
