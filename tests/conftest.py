"""
Conftest - Shared pytest fixtures for all test modules.
"""

import pytest
import pandas as pd
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


@pytest.fixture(scope="session")
def raw_orders():
    """Raw orders data — contains intentional defects."""
    path = os.path.join(os.path.dirname(__file__), "..", "data", "raw_orders.csv")
    return pd.read_csv(path)


@pytest.fixture(scope="session")
def source_orders():
    """Clean source orders."""
    path = os.path.join(os.path.dirname(__file__), "..", "data", "source_orders.csv")
    return pd.read_csv(path)


@pytest.fixture(scope="session")
def target_orders():
    """Target warehouse orders."""
    path = os.path.join(os.path.dirname(__file__), "..", "data", "target_orders.csv")
    return pd.read_csv(path)


REQUIRED_COLUMNS = [
    "order_id", "customer_id", "customer_name", "province",
    "product_id", "product_name", "category", "quantity",
    "unit_price_cad", "subtotal_cad", "tax_rate",
    "tax_amount_cad", "total_cad", "order_date", "status"
]
