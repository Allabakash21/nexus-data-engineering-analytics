# NEXUS – End-to-End Data Engineering & Analytics Platform

NEXUS is an end-to-end data engineering and analytics project built using an e-commerce dataset. It focuses on data quality assessment, data cleaning, relational modeling, analytical reporting, business intelligence, and machine learning.

## Project Overview

The project transforms raw e-commerce data into structured, analytics-ready datasets and business insights through a Python-based data pipeline, SQL star schema, analytical reports, and a dashboard.

## Key Features

- Dataset inventory and schema inspection
- Missing-value and duplicate analysis
- Invalid-value detection
- Key relationship validation
- Deep relationship investigation
- Date and time consistency analysis
- Data cleaning and transformation
- Star schema development
- Advanced analytics and machine learning
- Customer RFM segmentation
- Product category intelligence
- Seller performance scorecards
- Power BI DAX measures and dashboard blueprint

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data engineering and analytics |
| Pandas | Data processing and cleaning |
| SQL | Star schema and analytical views |
| Power BI | Business intelligence |
| DAX | Analytical measures |
| Machine Learning | Predictive analytics |
| HTML / CSS / JavaScript | Dashboard interface |

## Project Structure

```text
NEXUS_PROJECT/
├── dashboard/
├── data/
│   └── README.md
├── documentation/
│   └── NEXUS_Architecture_and_Findings.md
├── models/
│   └── late_delivery_classifier.pkl
├── python/
│   ├── 01_dataset_inventory.py
│   ├── 02_missing_values_analysis.py
│   ├── 03_duplicate_analysis.py
│   ├── 04_invalid_values_analysis.py
│   ├── 05_key_relationship_validation.py
│   ├── 06_deep_relationship_analysis.py
│   ├── 06_relationship_issue_investigation.py
│   ├── 07_date_consistency_analysis.py
│   ├── 08_data_cleaning_and_star_schema.py
│   └── 09_advanced_analytics_and_ml.py
├── powerbi/
│   ├── NEXUS_DAX_Measures.dax
│   ├── NEXUS_PowerBI_Blueprint.md
│   └── NEXUS_Theme.json
├── reports/
├── sql/
│   ├── 01_nexus_star_schema_ddl.sql
│   └── 02_nexus_analytical_views.sql
├── package.json
└── README.md
```

## Data Pipeline

1. Inspect raw datasets and understand their structure.
2. Analyze missing values, duplicates, and invalid records.
3. Validate relationships between datasets.
4. Investigate date and time consistency.
5. Clean and transform the data.
6. Build a dimensional star schema.
7. Perform advanced analytics and machine learning.
8. Generate business intelligence reports.

## Advanced Analytics

The project includes analytical outputs for:

- Customer RFM segmentation
- Product category intelligence
- Seller performance scorecards
- Late delivery classification

## Installation

Clone the repository:

```bash
git clone https://github.com/Allabakash21/nexus-data-engineering-analytics.git
```

Navigate to the project:

```bash
cd nexus-data-engineering-analytics
```

Install the required Python dependencies:

```bash
pip install pandas numpy scikit-learn
```

Additional dependencies may be required depending on the individual scripts.

## Running the Project

Run the data pipeline:

```bash
npm run pipeline
```

Start the dashboard:

```bash
npm run dev
```

The dashboard is configured to run locally at:

```text
http://127.0.0.1:8080/
```

## SQL Components

- Star schema DDL for dimensional data modeling.
- Analytical SQL views for business reporting.

## Power BI Components

- DAX measures
- Dashboard blueprint
- Custom theme configuration

## Documentation

See `documentation/NEXUS_Architecture_and_Findings.md` for additional architecture and findings.

## Dataset

The project uses an e-commerce dataset. Large raw and generated datasets are intentionally excluded from this GitHub repository. Refer to `data/README.md` for dataset setup instructions.

## Author

**Allabakash**

GitHub: https://github.com/Allabakash21

---
This project was developed as a practical exploration of data engineering, analytics, business intelligence, and machine learning.
