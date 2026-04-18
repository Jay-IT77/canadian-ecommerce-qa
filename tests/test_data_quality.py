"""
TEST SUITE 1: Data Quality & ETL Validation
Tests Canadian e-commerce order data for real-world defects.

Defects intentionally injected:
- Duplicate order IDs
- Null customer names
- Wrong tax calculations (province mismatch)
- Negative quantities
- Future order dates
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.data_validator import (
    check_duplicates,
    check_nulls,
    check_tax_calculations,
    check_negative_quantities,
    check_future_dates,
    check_row_count,
    check_valid_provinces,
    check_total_calculation,
)
from tests.conftest import REQUIRED_COLUMNS


class TestDuplicateDetection:

    def test_no_duplicate_order_ids(self, raw_orders):
        """
        DEFECT-001: Duplicate order IDs detected in raw data.
        Business Impact: Double-billing customers, inflated revenue reporting.
        Severity: P1 - Critical
        """
        result = check_duplicates(raw_orders, "order_id")
        assert result["passed"], (
            f"❌ DEFECT-001: Found {result['duplicate_count']} duplicate orders. "
            f"IDs: {result['duplicate_ids']}"
        )

    def test_source_has_no_duplicates(self, source_orders):
        """Clean source data should have zero duplicates."""
        result = check_duplicates(source_orders, "order_id")
        assert result["passed"], f"Source data has duplicates: {result['duplicate_ids']}"


class TestNullValidation:

    def test_no_null_customer_names(self, raw_orders):
        """
        DEFECT-002: Null customer names in raw orders.
        Business Impact: Cannot process shipment, CRM data corruption.
        Severity: P1 - Critical
        """
        result = check_nulls(raw_orders, ["customer_name"])
        col_result = result["column_results"]["customer_name"]
        assert col_result["passed"], (
            f"❌ DEFECT-002: {col_result['null_count']} orders have null customer_name"
        )

    @pytest.mark.parametrize("column", [
        "order_id", "customer_id", "province", "product_id",
        "unit_price_cad", "subtotal_cad", "total_cad", "order_date"
    ])
    def test_no_nulls_in_critical_columns(self, source_orders, column):
        """All critical columns must be non-null in clean data."""
        result = check_nulls(source_orders, [column])
        col_result = result["column_results"][column]
        assert col_result["passed"], (
            f"Column '{column}' has {col_result['null_count']} null values"
        )


class TestTaxValidation:

    def test_tax_calculations_match_province(self, raw_orders):
        """
        DEFECT-003: Tax amounts do not match province tax rates.
        Business Impact: Revenue loss, CRA compliance violations.
        Severity: P1 - Critical

        Canadian Tax Rates:
        - ON: 13% HST
        - BC: 12% HST
        - AB: 5% GST
        - QC: 14.975% QST+GST
        - NS: 15% HST
        - MB: 12% PST+GST
        """
        result = check_tax_calculations(raw_orders)
        assert result["passed"], (
            f"❌ DEFECT-003: {result['error_count']} orders have wrong tax. "
            f"Sample: {result['errors'][:2]}"
        )

    def test_total_equals_subtotal_plus_tax(self, source_orders):
        """Total CAD must equal subtotal + tax for all orders."""
        result = check_total_calculation(source_orders)
        assert result["passed"], (
            f"{result['error_count']} orders have total calculation errors: {result['errors'][:2]}"
        )

    def test_clean_data_tax_is_correct(self, source_orders):
        """Source data should pass all tax validations."""
        result = check_tax_calculations(source_orders)
        assert result["passed"], f"Source data tax errors: {result['errors']}"


class TestQuantityValidation:

    def test_no_negative_quantities(self, raw_orders):
        """
        DEFECT-004: Negative quantity values found.
        Business Impact: Inventory corruption, negative revenue calculations.
        Severity: P2 - High
        """
        result = check_negative_quantities(raw_orders)
        assert result["passed"], (
            f"❌ DEFECT-004: {result['negative_count']} orders have negative quantity. "
            f"Orders: {result['affected_orders']}"
        )

    def test_quantities_are_positive_in_source(self, source_orders):
        """All quantities in clean source data must be positive."""
        result = check_negative_quantities(source_orders)
        assert result["passed"], f"Negative quantities in source: {result['affected_orders']}"


class TestDateValidation:

    def test_no_future_order_dates(self, raw_orders):
        """
        DEFECT-005: Future-dated orders detected.
        Business Impact: Invalid reporting periods, forecasting errors.
        Severity: P2 - High
        """
        result = check_future_dates(raw_orders)
        assert result["passed"], (
            f"❌ DEFECT-005: {result['future_count']} orders have future dates. "
            f"Orders: {result['affected_orders']}"
        )

    def test_source_dates_are_valid(self, source_orders):
        """Source data should have no future dates."""
        result = check_future_dates(source_orders)
        assert result["passed"], f"Future dates in source: {result['affected_orders']}"


class TestETLRowCount:

    def test_row_count_matches_source_to_target(self, source_orders, target_orders):
        """
        ETL row count validation: source must equal target.
        Business Impact: Data loss during pipeline execution.
        Severity: P1 - Critical
        """
        result = check_row_count(source_orders, target_orders)
        assert result["passed"], (
            f"Row count mismatch: source={result['source_count']}, "
            f"target={result['target_count']}, diff={result['difference']}"
        )


class TestProvinceValidation:

    def test_all_provinces_are_valid_canadian(self, source_orders):
        """All province codes must be valid Canadian provinces."""
        result = check_valid_provinces(source_orders)
        assert result["passed"], (
            f"Invalid provinces found: {result['invalid_provinces']}"
        )

    def test_schema_columns_exist(self, source_orders):
        """All required columns must be present."""
        missing = [col for col in REQUIRED_COLUMNS if col not in source_orders.columns]
        assert not missing, f"Missing required columns: {missing}"
