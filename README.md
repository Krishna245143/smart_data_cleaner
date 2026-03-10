🚀 Smart Data Cleaner

A production-grade, intelligent data cleaning engine built with Python.

Automates schema detection, missing value strategies, outlier handling, categorical normalization, duplicate detection, audit reporting, and dataset quality insights — with a single CLI command.

This project is designed to simulate the mindset and work quality of a real Data Engineer (2–3 YOE).

📌 Why This Project Exists

In real companies, 80% of engineering time is wasted cleaning inconsistent, messy, non-standardized data.

This tool solves that.

It transforms any CSV/JSON/Excel/Parquet file into a clean, analysis-ready dataset and generates a detailed audit report explaining every action — exactly how production data quality frameworks work.

Recruiters will see:

✔ advanced engineering thinking
✔ modular architecture
✔ production-quality logging
✔ clean code practices
✔ statistical decision-making
✔ pipeline-ready output

This is NOT a student project.
This is data engineering in the real world.

🌟 Key Features (Industry-Grade)
🧠 1. Intelligent Schema Detection

Automatically identifies:

numeric stored as text

dates in mixed formats

categorical columns

free text

high-cardinality features

unknown/empty columns

🔧 2. Duplicate Handling

Exact duplicate rows

Duplicate columns (same values)

Zero-information columns

🧹 3. Missing Value Imputation (AI-Like)

Skew-aware numeric imputation

symmetric → mean

skewed → median

categorical → mode

datetime → forward fill

text → “Unknown”

columns >40% missing → recommended for dropping

📈 4. Outlier Detection (IQR)

Extreme outliers (>3×IQR) → removed

Mild outliers (1.5–3×IQR) → capped/floored

Detailed reasoning included in report

🔤 5. Categorical Standardization

whitespace stripping

case normalization

symbol removal

city/category normalization

noise cleaning

📑 6. JSON Audit Report (Enterprise-Ready)

Every action is logged with:

pre-clean stats

post-clean stats

missingness summary

imputation rationale

outlier summary

schema corrections

recommendations for ML pipelines

📦 7. CLI Tool (Zero UI)

Pipeline-style usage:

python main.py --file=<path_to_data>


Works with:

CSV

Excel

Parquet

JSON

🧰 8. Modular Architecture for Enterprise Use

The project uses a clean package layout:

smart_data_cleaner/
│
├── cleaner/
│   ├── engine.py        # main pipeline
│   ├── schema.py        # schema detection + fixes
│   ├── missing.py       # imputation logic
│   ├── outliers.py      # IQR handling
│   ├── duplicates.py    # duplicate columns/rows
│   ├── categorical.py   # text + category cleaning
│   ├── summary.py       # final dataset summary
│   ├── utils.py         # logging utilities
│   └── __init__.py
│
├── main.py

└── requirements.txt

python main.py --file sales_test_data.csv
