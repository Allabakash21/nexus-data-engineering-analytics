
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

ECOM = BASE / "data/raw/ecommerce"
REPORTS = BASE / "reports"

orders = pd.read_csv(ECOM / "olist_orders_dataset.csv")

date_columns = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for col in date_columns:
    orders[col] = pd.to_datetime(
        orders[col], errors="coerce"
    )

issues = []

def record_issue(issue, mask):
    for index in orders.index[mask.fillna(False)]:
        issues.append({
            "order_id": orders.loc[index, "order_id"],
            "issue": issue
        })

# 1. Approval before purchase
record_issue(
    "Approval before purchase",
    orders["order_approved_at"] <
    orders["order_purchase_timestamp"]
)

# 2. Carrier handover before purchase
record_issue(
    "Carrier handover before purchase",
    orders["order_delivered_carrier_date"] <
    orders["order_purchase_timestamp"]
)

# 3. Customer delivery before purchase
record_issue(
    "Customer delivery before purchase",
    orders["order_delivered_customer_date"] <
    orders["order_purchase_timestamp"]
)

# 4. Customer delivery before carrier handover
record_issue(
    "Customer delivery before carrier handover",
    orders["order_delivered_customer_date"] <
    orders["order_delivered_carrier_date"]
)

# 5. Actual delivery after estimated delivery
record_issue(
    "Delivery after estimated delivery",
    orders["order_delivered_customer_date"] >
    orders["order_estimated_delivery_date"]
)

# Export results
report = pd.DataFrame(
    issues,
    columns=["order_id", "issue"]
)

output = REPORTS / "11_date_consistency_report.csv"

report.to_csv(output, index=False)

print("=" * 60)
print("NEXUS - DATE & TIME CONSISTENCY ANALYSIS")
print("=" * 60)

if report.empty:
    print("No chronological issues detected.")
else:
    print(report.groupby("issue").size().to_string())

print("\nTotal date consistency issues:", len(report))
print("Report saved at:", output)
