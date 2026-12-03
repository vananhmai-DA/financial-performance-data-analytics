
import pandas as pd
from pathlib import Path

# 1. Define project directories
project_dir = Path(__file__).resolve().parent.parent
data_path = (
    project_dir
    / "Data"
    / "processed"
    / "annual_pl_2020_2025_standardized.csv"
)

# 2. Load the standardized P&L dataset
df = pd.read_csv(data_path)

# 3. Reshape the dataset for financial validation
financials = df.pivot(
    index="year",
    columns="standard_metric",
    values="selected_value"
)

# 4. Define reconciliation checks
checks = {
    "EBIT_RECONCILIATION": (
        financials["ebitda"]
        + financials["depreciation_amortization_impairment"]
        - financials["ebit"]
    ),
    "EBT_RECONCILIATION": (
        financials["ebit"]
        + financials["net_finance_costs"]
        - financials["profit_before_tax"]
    ),
    "NET_PROFIT_RECONCILIATION": (
        financials["profit_before_tax"]
        + financials["income_taxes"]
        - financials["consolidated_net_profit"]
    )
}

# 5. Create validation results
validation_results = pd.DataFrame(checks)

# 6. Apply an initial tolerance of EUR 1 million
tolerance = 1.0

validation_status = (
    validation_results.abs() <= tolerance
)

# 7. Display validation results
print("\nFINANCIAL RECONCILIATION DIFFERENCES:")
print(validation_results.to_string())

print("\nVALIDATION STATUS:")
print(validation_status.to_string())

print("\nFAILED CHECKS:")
print((~validation_status).sum())

# 8. Export validation results
audit_dir = project_dir / "Data" / "audit"
audit_dir.mkdir(parents=True, exist_ok=True)

output_path = audit_dir / "financial_validation_results.csv"

validation_results.to_csv(
    output_path,
    encoding="utf-8-sig"
)

print("\nVALIDATION RESULTS EXPORTED:")
print(output_path)



# 9. Validate dataset completeness and uniqueness
expected_years = set(range(2020, 2026))
actual_years = set(df["year"].unique())

assert actual_years == expected_years, (
    "Unexpected fiscal-year coverage."
)

assert len(df) == 126, (
    "Unexpected number of financial records."
)

assert df.duplicated(
    subset=["year", "standard_metric"]
).sum() == 0, (
    "Duplicate standardized metric-year combinations found."
)

# 10. Check missing values in essential columns
essential_columns = [
    "year",
    "standard_metric",
    "selected_value",
    "unit",
    "selected_source"
]

missing_summary = df[essential_columns].isna().sum()

print("\nDATA COMPLETENESS CHECK:")
print(missing_summary)

assert missing_summary.sum() == 0, (
    "Missing values detected in essential columns."
)

# 11. Review unresolved or provisional verification statuses
print("\nVERIFICATION STATUS SUMMARY:")
print(
    df["verification_status"]
    .fillna("NOT_CLASSIFIED")
    .value_counts()
)

# 12. Check unit consistency for each financial metric
unit_counts = df.groupby(
    "standard_metric"
)["unit"].nunique()

inconsistent_units = unit_counts[unit_counts > 1]

print("\nMETRICS WITH INCONSISTENT UNITS:")
print(inconsistent_units)

assert inconsistent_units.empty, (
    "Inconsistent units detected."
)

print("\nDATA QUALITY VALIDATION PASSED.")
