"""
Data Validation Utilities
Core validation logic for Canadian e-commerce data quality checks.
"""

import pandas as pd
from datetime import datetime


PROVINCE_TAX_RATES = {
    "ON": 0.13,
    "BC": 0.12,
    "AB": 0.05,
    "QC": 0.14975,
    "NS": 0.15,
    "MB": 0.12,
}


def load_data(filepath):
    return pd.read_csv(filepath)


def check_duplicates(df, column="order_id"):
    duplicates = df[df.duplicated(subset=[column], keep=False)]
    return {
        "passed": len(duplicates) == 0,
        "duplicate_count": len(duplicates),
        "duplicate_ids": duplicates[column].unique().tolist(),
    }


def check_nulls(df, required_columns):
    results = {}
    all_passed = True
    for col in required_columns:
        null_count = df[col].isnull().sum()
        passed = null_count == 0
        if not passed:
            all_passed = False
        results[col] = {"passed": passed, "null_count": int(null_count)}
    return {"passed": all_passed, "column_results": results}


def check_tax_calculations(df, tolerance=0.02):
    """Validate that tax amounts match province tax rates."""
    errors = []
    for _, row in df.iterrows():
        province = row["province"]
        if province not in PROVINCE_TAX_RATES:
            continue
        expected_rate = PROVINCE_TAX_RATES[province]
        expected_tax = round(row["subtotal_cad"] * expected_rate, 2)
        actual_tax = round(row["tax_amount_cad"], 2)
        if abs(expected_tax - actual_tax) > tolerance:
            errors.append({
                "order_id": row["order_id"],
                "province": province,
                "expected_tax": expected_tax,
                "actual_tax": actual_tax,
                "difference": round(actual_tax - expected_tax, 2),
            })
    return {
        "passed": len(errors) == 0,
        "error_count": len(errors),
        "errors": errors,
    }


def check_negative_quantities(df):
    negatives = df[df["quantity"] <= 0]
    return {
        "passed": len(negatives) == 0,
        "negative_count": len(negatives),
        "affected_orders": negatives["order_id"].tolist(),
    }


def check_future_dates(df, date_column="order_date"):
    today = datetime.today()
    df_copy = df.copy()
    df_copy[date_column] = pd.to_datetime(df_copy[date_column], errors="coerce")
    future = df_copy[df_copy[date_column] > today]
    return {
        "passed": len(future) == 0,
        "future_count": len(future),
        "affected_orders": future["order_id"].tolist(),
    }


def check_row_count(source_df, target_df):
    source_count = len(source_df)
    target_count = len(target_df)
    return {
        "passed": source_count == target_count,
        "source_count": source_count,
        "target_count": target_count,
        "difference": source_count - target_count,
    }


def check_valid_provinces(df):
    valid = set(PROVINCE_TAX_RATES.keys())
    invalid = df[~df["province"].isin(valid)]
    return {
        "passed": len(invalid) == 0,
        "invalid_count": len(invalid),
        "invalid_provinces": invalid["province"].unique().tolist(),
    }


def check_total_calculation(df, tolerance=0.02):
    """Validate that total = subtotal + tax."""
    errors = []
    for _, row in df.iterrows():
        expected_total = round(row["subtotal_cad"] + row["tax_amount_cad"], 2)
        actual_total = round(row["total_cad"], 2)
        if abs(expected_total - actual_total) > tolerance:
            errors.append({
                "order_id": row["order_id"],
                "expected_total": expected_total,
                "actual_total": actual_total,
            })
    return {
        "passed": len(errors) == 0,
        "error_count": len(errors),
        "errors": errors,
    }
