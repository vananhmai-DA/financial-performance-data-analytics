
from pathlib import Path

import pandas as pd


# 1. Define project directories
project_dir = Path(__file__).resolve().parent.parent

data_path = (
    project_dir
    / "Data"
    / "processed"
    / "annual_bs_2020_2025_standardized.csv"
)

audit_dir = project_dir / "Data" / "audit"
audit_dir.mkdir(parents=True, exist_ok=True)

# 2. Load standardized Balance Sheet
df = pd.read_csv(data_path)

# 3. Validate dataset structure
assert len(df) == 263, "Unexpected number of records."

assert not df.duplicated(
    subset=["year", "standard_metric"]
).any(), "Duplicate metric-year records found."

assert set(df["year"]) == set(range(2020, 2026)), (
    "Unexpected fiscal-year coverage."
)

# 4. Convert selected records to a wide format
bs = df.pivot(
    index="year",
    columns="metric_original",
    values="selected_value"
)

# 5. Define Balance Sheet reconciliation checks
checks = {
    "ASSET_COMPONENTS": (
        bs["Noncurrent assets"]
        + bs["Current assets"]
        - bs["Total assets"]
    ),

    "ACCOUNTING_EQUATION": (
        bs["Total assets"]
        - bs["Total equity and liabilities"]
    ),

    "EQUITY_AND_LIABILITIES": (
        bs["Equity"]
        + bs["Non-current provisions and liabilities"]
        + bs["Current provisions and liabilities"]
        - bs["Total equity and liabilities"]
    ),

    "EQUITY_COMPONENTS": (
        bs["Equity attributable to DPAG shareholders"]
        + bs["Non controlling interests"]
        - bs["Equity"]
    )
}

# 6. Calculate validation differences
validation = pd.DataFrame(checks)

# 7. Apply a preliminary tolerance in EUR million
tolerance = 1.0

validation_long = (
    validation.reset_index()
    .melt(
        id_vars="year",
        var_name="validation_check",
        value_name="difference_eur_million"
    )
)

validation_long["validation_passed"] = (
    validation_long["difference_eur_million"].notna()
    & (
        validation_long["difference_eur_million"].abs()
        <= tolerance
    )
)

# 8. Display reconciliation results
print("\nBALANCE SHEET VALIDATION DIFFERENCES:")
print(validation.to_string())

print("\nVALIDATION STATUS:")
print(
    validation_long.pivot(
        index="year",
        columns="validation_check",
        values="validation_passed"
    ).to_string()
)

print("\nFAILED CHECKS:")
failed_checks = validation_long.loc[
    ~validation_long["validation_passed"]
]

print("Total failed checks:", len(failed_checks))

if failed_checks.empty:
    print("None")
else:
    print(failed_checks.to_string(index=False))

# 9. Review outstanding audit issues
pending = df.loc[
    df["verification_status"]
    == "PENDING_CAUSE_CONFIRMATION",
    [
        "year",
        "metric_original",
        "selected_value",
        "verification_status",
        "reason_detail"
    ]
]

print("\nOUTSTANDING SOURCE RECONCILIATION ISSUES:")
print(pending.to_string(index=False))

# 10. Export validation results
output_path = audit_dir / "bs_financial_validation_results.csv"

validation_long.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nVALIDATION RESULTS EXPORTED:")
print(output_path)

print("\nDATASET VALIDATION SUMMARY:")
print("Total checks:", len(validation_long))
print("Passed:", validation_long["validation_passed"].sum())
print("Failed:", len(failed_checks))
