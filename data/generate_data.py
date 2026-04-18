"""
Canadian E-Commerce Dataset Generator
Generates realistic Canadian retail data with intentional defects for QA testing.
"""

import pandas as pd
import random
from datetime import datetime, timedelta
import os

random.seed(42)

PROVINCES = {
    "ON": {"tax": 0.13, "tax_name": "HST"},
    "BC": {"tax": 0.12, "tax_name": "HST"},
    "AB": {"tax": 0.05, "tax_name": "GST"},
    "QC": {"tax": 0.14975, "tax_name": "QST+GST"},
    "NS": {"tax": 0.15, "tax_name": "HST"},
    "MB": {"tax": 0.12, "tax_name": "PST+GST"},
}

PRODUCTS = [
    {"id": "P001", "name": "Wireless Headphones", "price": 89.99, "category": "Electronics"},
    {"id": "P002", "name": "Running Shoes", "price": 129.99, "category": "Footwear"},
    {"id": "P003", "name": "Coffee Maker", "price": 59.99, "category": "Appliances"},
    {"id": "P004", "name": "Winter Jacket", "price": 199.99, "category": "Clothing"},
    {"id": "P005", "name": "Yoga Mat", "price": 39.99, "category": "Sports"},
    {"id": "P006", "name": "Blender", "price": 79.99, "category": "Appliances"},
    {"id": "P007", "name": "Laptop Stand", "price": 49.99, "category": "Electronics"},
    {"id": "P008", "name": "Water Bottle", "price": 24.99, "category": "Sports"},
]

CUSTOMERS = [
    {"id": "C001", "name": "Liam Tremblay", "email": "liam.tremblay@email.ca", "province": "QC"},
    {"id": "C002", "name": "Emma Singh", "email": "emma.singh@email.ca", "province": "ON"},
    {"id": "C003", "name": "Noah Patel", "email": "noah.patel@email.ca", "province": "BC"},
    {"id": "C004", "name": "Olivia MacDonald", "email": "olivia.mac@email.ca", "province": "NS"},
    {"id": "C005", "name": "William Chen", "email": "will.chen@email.ca", "province": "AB"},
    {"id": "C006", "name": "Sophia Kowalski", "email": "sophia.k@email.ca", "province": "MB"},
    {"id": "C007", "name": "James Nguyen", "email": "james.n@email.ca", "province": "ON"},
    {"id": "C008", "name": "Ava Okafor", "email": "ava.o@email.ca", "province": "BC"},
]

def generate_orders(num_orders=120):
    orders = []
    start_date = datetime(2024, 1, 1)

    for i in range(1, num_orders + 1):
        customer = random.choice(CUSTOMERS)
        product = random.choice(PRODUCTS)
        province = customer["province"]
        tax_rate = PROVINCES[province]["tax"]
        quantity = random.randint(1, 5)
        subtotal = round(product["price"] * quantity, 2)
        tax_amount = round(subtotal * tax_rate, 2)
        total = round(subtotal + tax_amount, 2)
        order_date = start_date + timedelta(days=random.randint(0, 365))

        orders.append({
            "order_id": f"ORD-{i:04d}",
            "customer_id": customer["id"],
            "customer_name": customer["name"],
            "province": province,
            "product_id": product["id"],
            "product_name": product["name"],
            "category": product["category"],
            "quantity": quantity,
            "unit_price_cad": product["price"],
            "subtotal_cad": subtotal,
            "tax_rate": tax_rate,
            "tax_amount_cad": tax_amount,
            "total_cad": total,
            "order_date": order_date.strftime("%Y-%m-%d"),
            "status": random.choice(["completed", "completed", "completed", "returned", "pending"]),
        })

    return pd.DataFrame(orders)


def inject_defects(df):
    """Inject realistic defects for QA detection."""
    defective = df.copy()

    # DEFECT 1: Duplicate orders (same order_id)
    duplicate_rows = defective.iloc[0:3].copy()
    defective = pd.concat([defective, duplicate_rows], ignore_index=True)

    # DEFECT 2: Null customer names
    defective.loc[10:12, "customer_name"] = None

    # DEFECT 3: Wrong tax calculation (province mismatch)
    defective.loc[20:22, "tax_rate"] = 0.05
    defective.loc[20:22, "tax_amount_cad"] = round(defective.loc[20:22, "subtotal_cad"] * 0.05, 2)
    defective.loc[20:22, "total_cad"] = round(
        defective.loc[20:22, "subtotal_cad"] + defective.loc[20:22, "tax_amount_cad"], 2
    )

    # DEFECT 4: Negative quantity (data entry error)
    defective.loc[30:31, "quantity"] = -1

    # DEFECT 5: Future order dates
    defective.loc[40:41, "order_date"] = "2099-01-01"

    return defective


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)

    clean_df = generate_orders(120)
    clean_df.to_csv("data/source_orders.csv", index=False)
    print(f"✅ Generated {len(clean_df)} clean source orders")

    defective_df = inject_defects(clean_df)
    defective_df.to_csv("data/raw_orders.csv", index=False)
    print(f"⚠️  Generated {len(defective_df)} raw orders with defects injected")

    clean_df.to_csv("data/target_orders.csv", index=False)
    print(f"✅ Generated {len(clean_df)} target orders")
