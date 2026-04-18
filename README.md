# 🍁 Canadian E-Commerce QA & Data Intelligence Platform

> **End-to-end QA automation + data quality framework built on realistic Canadian retail data.**  
> Covers ETL validation, Selenium UI testing, CI/CD pipeline, and Jira-style defect reporting.

---

## 🎯 What This Project Does

This framework validates a Canadian e-commerce order pipeline from raw data ingestion through to the data warehouse. It detects **5 real-world defects** injected into the pipeline — each documented with severity, business impact, and root cause.

---

## 🐛 Defects Detected (All P1/P2)

| Defect ID | Severity | Issue | Business Impact |
|-----------|----------|-------|----------------|
| JIRA-001 | 🔴 P1 Critical | Duplicate Order IDs | Double-billing, inflated revenue |
| JIRA-002 | 🔴 P1 Critical | Null Customer Names | Shipment failure, CRM corruption |
| JIRA-003 | 🔴 P1 Critical | Wrong Tax Rate (Province Mismatch) | CRA compliance violation |
| JIRA-004 | 🟠 P2 High | Negative Quantity Values | Inventory corruption |
| JIRA-005 | 🟠 P2 High | Future-Dated Orders (Year 2099) | Forecasting errors |

---

## 🧪 Test Suites

### 1. Data Quality & ETL (`test_data_quality.py`)
- Duplicate detection
- Null field validation
- Canadian tax rate validation (HST/GST/PST per province)
- Negative quantity checks
- Future date detection
- Row count ETL validation
- Schema validation

### 2. Analytics & Business Logic (`test_analytics.py`)
- Revenue validation by province
- KPI calculations
- Subtotal = price × quantity
- Jira defect log verification (JIRA-001 through JIRA-005)
- Parametrized order status testing

### 3. Selenium UI Tests (`test_selenium_ui.py`)
- Dashboard page load validation
- KPI card rendering
- Defect table presence
- CAD currency display
- Province section validation

---

## 🍁 Canadian Tax Rates Validated

| Province | Rate | Type |
|----------|------|------|
| ON | 13% | HST |
| BC | 12% | HST |
| AB | 5% | GST |
| QC | 14.975% | QST+GST |
| NS | 15% | HST |
| MB | 12% | PST+GST |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python | Core language |
| pytest | Test framework |
| pandas | Data manipulation & ETL validation |
| Selenium WebDriver | UI automation |
| GitHub Actions | CI/CD pipeline |
| pytest-html | HTML test reports |
| SQLite/SQL | Data storage & querying |

---

## ▶️ How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate test data
cd data && python generate_data.py && cd ..

# 3. Run all data quality tests
pytest tests/test_data_quality.py -v --html=reports/data_quality_report.html --self-contained-html

# 4. Run analytics tests
pytest tests/test_analytics.py -v --html=reports/analytics_report.html --self-contained-html

# 5. Run Selenium UI tests (requires Chrome)
pytest tests/test_selenium_ui.py -v --html=reports/selenium_report.html --self-contained-html

# 6. Run everything
pytest tests/ -v --html=reports/full_report.html --self-contained-html
```

---

## 📊 Dashboard

Open `dashboard/index.html` in your browser to view:
- Revenue by Canadian province
- Product category breakdown
- Test suite results
- Live defect log table
- Canadian tax rate chart

---

## 📁 Project Structure

```
canadian-ecommerce-qa/
├── data/
│   ├── generate_data.py      # Synthetic data generator + defect injection
│   ├── raw_orders.csv        # Defective raw data (ETL input)
│   ├── source_orders.csv     # Clean source data
│   └── target_orders.csv     # Expected warehouse output
├── tests/
│   ├── conftest.py           # Shared pytest fixtures
│   ├── test_data_quality.py  # ETL & data quality tests
│   ├── test_analytics.py     # Business logic & Jira defect tests
│   └── test_selenium_ui.py   # Selenium UI tests
├── utils/
│   └── data_validator.py     # Reusable validation functions
├── dashboard/
│   └── index.html            # Interactive QA dashboard
├── reports/                  # Generated HTML test reports
├── .github/workflows/
│   └── qa-pipeline.yml       # GitHub Actions CI/CD
├── requirements.txt
└── README.md
```

---

## 👤 Author

**Jay Raval** — QA Automation Engineer & Data QA Specialist  
📧 ravaljay2126@gmail.com  
🔗 [LinkedIn](https://www.linkedin.com/in/jay-777-raval/)  
🐙 [GitHub](https://github.com/Jay-IT77)
