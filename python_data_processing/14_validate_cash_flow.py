
from pathlib import Path

import pandas as pd


# 1. Define project directories
project_dir = Path(__file__).resolve().parent.parent

data_path = (
    project_dir
    / "Data"
    / "processed"
    / "annual_cf_2020_2025_standardized.csv"
)

audit_dir = project_dir / "Data" / "audit"
audit_dir.mkdir(parents=True, exist_ok=True)


# 2. Load standardized Cash Flow data
df = pd.read_csv(data_path)

assert len(df) == 78, (
    "Unexpected Cash Flow record count."
)

assert not df.duplicated(
    ["year", "standard_metric"]
).any(), (
    "Duplicate metric-year records found."
)

assert set(df["year"]) == set(range(2020, 2026)), (
    "Unexpected fiscal-year coverage."
)

assert df["selected_value"].notna().all(), (
    "Missing Cash Flow values."
)


# 3. Pivot financial data
cf = df.pivot(
    index="year",
    columns="standard_metric",
    values="selected_value"
)


# 4. Define required financial metrics
required_metrics = [
    "ebit",
    "depreciation_amortization",
    "change_in_provisions",
    "income_taxes_paid",
    "other_operating_adjustments",
    "operating_cf_before_wc",
    "changes_in_working_capital",
    "operating_cf_after_wc",
    "net_capex",
    "net_cash_for_leases",
    "net_ma",
    "net_interest",
    "free_cash_flow"
]

missing_metrics = (
    set(required_metrics) - set(cf.columns)
)

assert not missing_metrics, (
    f"Missing Cash Flow metrics: {missing_metrics}"
)


# 5. Calculate Operating Cash Flow before Working Capital
cf["calculated_ocf_before_wc"] = (
    cf["ebit"]
    + cf["depreciation_amortization"]
    + cf["change_in_provisions"]
    + cf["income_taxes_paid"]
    + cf["other_operating_adjustments"]
)

cf["difference_ocf_before_wc"] = (
    cf["calculated_ocf_before_wc"]
    - cf["operating_cf_before_wc"]
)


# 6. Calculate Operating Cash Flow after Working Capital
cf["calculated_ocf_after_wc"] = (
    cf["operating_cf_before_wc"]
    + cf["changes_in_working_capital"]
)

cf["difference_ocf_after_wc"] = (
    cf["calculated_ocf_after_wc"]
    - cf["operating_cf_after_wc"]
)


# 7. Calculate Free Cash Flow
cf["calculated_fcf"] = (
    cf["operating_cf_after_wc"]
    + cf["net_capex"]
    + cf["net_cash_for_leases"]
    + cf["net_ma"]
    + cf["net_interest"]
)

cf["difference_fcf"] = (
    cf["calculated_fcf"]
    - cf["free_cash_flow"]
)


# 8. Define year-specific and check-specific validation tolerances
# Older source values are reported in whole EUR millions.
# FY 2024 and FY 2025 selected values have higher precision.

tolerances = {
    2020: {
        "OPERATING_CF_BEFORE_WC": 3.0,
        "OPERATING_CF_AFTER_WC": 1.5,
        "FREE_CASH_FLOW": 3.0
    },
    2021: {
        "OPERATING_CF_BEFORE_WC": 3.0,
        "OPERATING_CF_AFTER_WC": 1.5,
        "FREE_CASH_FLOW": 3.0
    },
    2022: {
        "OPERATING_CF_BEFORE_WC": 3.0,
        "OPERATING_CF_AFTER_WC": 1.5,
        "FREE_CASH_FLOW": 3.0
    },
    2023: {
        "OPERATING_CF_BEFORE_WC": 3.0,
        "OPERATING_CF_AFTER_WC": 1.5,
        "FREE_CASH_FLOW": 3.0
    },
    2024: {
        "OPERATING_CF_BEFORE_WC": 0.01,
        "OPERATING_CF_AFTER_WC": 0.01,
        "FREE_CASH_FLOW": 0.01
    },
    2025: {
        "OPERATING_CF_BEFORE_WC": 0.01,
        "OPERATING_CF_AFTER_WC": 0.01,
        "FREE_CASH_FLOW": 0.01
    }
}


# 9. Build financial validation results
validation_records = []

checks = {
    "OPERATING_CF_BEFORE_WC": "difference_ocf_before_wc",
    "OPERATING_CF_AFTER_WC": "difference_ocf_after_wc",
    "FREE_CASH_FLOW": "difference_fcf"
}

for year in cf.index:

    for check_name, difference_column in checks.items():

        difference = cf.loc[year, difference_column]
        tolerance = tolerances[year][check_name]

        passed = (
            pd.notna(difference)
            and abs(difference) <= tolerance
        )

        validation_records.append({
            "year": int(year),
            "validation_check": check_name,
            "difference_eur_million": difference,
            "tolerance_eur_million": tolerance,
            "validation_passed": bool(passed)
        })

validation = pd.DataFrame(validation_records)


# 10. Display financial validation differences
print("\nCASH FLOW VALIDATION DIFFERENCES:")

difference_summary = validation.pivot(
    index="year",
    columns="validation_check",
    values="difference_eur_million"
)

print(difference_summary.to_string())


# 11. Display validation status
print("\nVALIDATION STATUS:")

status_summary = validation.pivot(
    index="year",
    columns="validation_check",
    values="validation_passed"
)

print(status_summary.to_string())


# 12. Identify failed checks
failed_checks = validation.loc[
    ~validation["validation_passed"]
]

print("\nFAILED CHECKS:")
print("Total failed checks:", len(failed_checks))

if failed_checks.empty:
    print("None")
else:
    print(failed_checks.to_string(index=False))


# 13. Preserve unresolved source audit items
pending = df.loc[
    df["verification_status"]
    == "PENDING_CAUSE_CONFIRMATION",
    [
        "year",
        "standard_metric",
        "selected_value",
        "difference",
        "reason_detail"
    ]
]

print("\nUNRESOLVED SOURCE RECONCILIATION ISSUES:")

if pending.empty:
    print("None")
else:
    print(pending.to_string(index=False))


# 14. Export financial validation results
output_path = (
    audit_dir
    / "cf_financial_validation_results.csv"
)

validation.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)


# 15. Display final summary
print("\nCASH FLOW DATASET VALIDATION SUMMARY:")
print("Total checks:", len(validation))
print(
    "Passed:",
    int(validation["validation_passed"].sum())
)
print("Failed:", len(failed_checks))
print("Years validated:", cf.index.nunique())

print("\nVALIDATION RESULTS EXPORTED:")
print(output_path)

# 16. Display source audit summary
print("\nSOURCE RECONCILIATION SUMMARY:")

source_status = df["verification_status"].value_counts(
    dropna=False
)

print(source_status.to_string())

pending_count = (
    df["verification_status"]
    == "PENDING_CAUSE_CONFIRMATION"
).sum()

print("\nUnresolved source issues:", pending_count)