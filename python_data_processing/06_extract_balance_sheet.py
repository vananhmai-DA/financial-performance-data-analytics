
import re
from pathlib import Path

import pandas as pd


# 1. Define project directories
project_dir = Path(__file__).resolve().parent.parent
statbook_dir = project_dir / "Data" / "Statbook"

# 2. Find all Statbook files
statbook_files = sorted(statbook_dir.glob("*.xlsx"))

if not statbook_files:
    raise FileNotFoundError("No Statbook files found.")

print("STATBOOK FILES FOUND:", len(statbook_files))

# 3. Initialize a list for extracted observations
all_records = []

# 4. Extract year-end Balance Sheet data
for file_path in statbook_files:

    print(f"\nProcessing: {file_path.name}")

    df = pd.read_excel(
        file_path,
        sheet_name="Balance Sheet",
        header=None
    )

    # Identify Q4 columns as year-end reporting dates
    year_end_columns = {}

    for col in df.columns:
        header = str(df.iloc[1, col]).strip()

        match = re.fullmatch(r"Q4\s+(20\d{2})", header)

        if match:
            year = int(match.group(1))

            if 2020 <= year <= 2025:
                year_end_columns[col] = year

    print("Year-end columns:", year_end_columns)

    # Extract balance sheet metrics for each year
    for col, year in year_end_columns.items():

        temp = df.iloc[2:, [0, col]].copy()
        temp.columns = ["metric", "value"]

        # Remove missing metric names
        temp = temp.dropna(subset=["metric"])

        # Standardize whitespace in metric labels
        temp["metric"] = (
            temp["metric"].astype(str).str.strip()
        )

        # Convert reported values to numeric
        temp["value"] = pd.to_numeric(
            temp["value"],
            errors="coerce"
        )

        # Remove footnotes and non-numeric rows
        temp = temp.dropna(subset=["value"])

        # Preserve reporting year and source details
        temp["year"] = year
        temp["source_file"] = file_path.name

        source_year_match = re.search(
            r"(20\d{2})\.xlsx$",
            file_path.name
        )

        if source_year_match is None:
            raise ValueError(
                f"Cannot identify source year: {file_path.name}"
            )

        temp["source_year"] = int(
            source_year_match.group(1)
        )

        all_records.append(temp)

# 5. Combine all extracted observations
balance_sheet_all = pd.concat(
    all_records,
    ignore_index=True
)

# 6. Display extraction summary
print("\nBALANCE SHEET EXTRACTION SUMMARY:")
print("Total records:", len(balance_sheet_all))

print("\nRECORDS BY YEAR:")
print(balance_sheet_all.groupby("year").size())

print("\nUNIQUE METRICS BY YEAR:")
print(
    balance_sheet_all.groupby("year")["metric"].nunique()
)

# 7. Check duplicate metric-year-source combinations
duplicate_count = balance_sheet_all.duplicated(
    subset=["year", "metric", "source_file"]
).sum()

print("\nDUPLICATE SOURCE RECORDS:", duplicate_count)

assert duplicate_count == 0, (
    "Duplicate metric-year-source records found."
)

# 8. Inspect available reporting versions
source_counts = (
    balance_sheet_all
    .groupby(["year", "metric"])["source_file"]
    .nunique()
)

print("\nSOURCE COVERAGE:")
print("Single-source metrics:", (source_counts == 1).sum())
print("Multi-source metrics:", (source_counts > 1).sum())

print("\nEXTRACTION COMPLETED.")



# 9. Identify metrics with inconsistent year coverage
metric_year_coverage = (
    balance_sheet_all
    .groupby("metric")["year"]
    .nunique()
    .sort_values()
)

print("\nMETRICS NOT PRESENT IN ALL SIX YEARS:")
print(
    metric_year_coverage[
        metric_year_coverage < 6
    ].to_string()
)

# 10. Find metrics reported in only one source
source_coverage = (
    balance_sheet_all
    .groupby(["year", "metric"])["source_file"]
    .nunique()
    .reset_index(name="source_count")
)

single_source = source_coverage[
    source_coverage["source_count"] == 1
]

# 11. Focus on FY 2022 and FY 2023
review_years = [2022, 2023]

review_records = balance_sheet_all.merge(
    single_source[["year", "metric"]],
    on=["year", "metric"],
    how="inner"
)

review_records = review_records[
    review_records["year"].isin(review_years)
]

print("\nSINGLE-SOURCE METRICS IN 2022 AND 2023:")
print(
    review_records[
        ["year", "metric", "value", "source_file"]
    ].sort_values(
        by=["year", "metric"]
    ).to_string(index=False)
)

# 12. Display the full set of metrics for FY 2022
print("\nALL METRIC LABELS IN FY 2022:")
for metric in sorted(
    balance_sheet_all.loc[
        balance_sheet_all["year"] == 2022,
        "metric"
    ].unique()
):
    print("-", metric)


# 13. Compare FY 2022 tax-related balances across sources
tax_metrics = [
    "Income tax assets",
    "Current income tax assets",
    "Non-current income tax assets",
    "Income tax liabilities",
    "Current income tax liabilities",
    "Non-current income tax liabilities",
    "Deferred tax assets",
    "Deferred tax liabilities"
]

tax_comparison = balance_sheet_all.loc[
    (balance_sheet_all["year"] == 2022)
    & balance_sheet_all["metric"].isin(tax_metrics),
    ["year", "metric", "value", "source_file", "source_year"]
].sort_values(
    by=["source_year", "metric"]
)

print("\nFY 2022 TAX BALANCE COMPARISON:")
print(tax_comparison.to_string(index=False))

# 14. Compare key balance sheet totals between sources
key_metrics = [
    "Total assets",
    "Total equity and liabilities",
    "Current assets",
    "Noncurrent assets",
    "Equity"
]

totals_comparison = balance_sheet_all.loc[
    (balance_sheet_all["year"] == 2022)
    & balance_sheet_all["metric"].isin(key_metrics),
    ["metric", "value", "source_file"]
].sort_values(
    by=["metric", "source_file"]
)

print("\nFY 2022 BALANCE SHEET TOTALS:")
print(totals_comparison.to_string(index=False))


# 15. Compare all matching FY 2022 metrics across reporting versions
fy2022 = balance_sheet_all.loc[
    balance_sheet_all["year"] == 2022,
    ["metric", "value", "source_year"]
].copy()

comparison_2022 = fy2022.pivot(
    index="metric",
    columns="source_year",
    values="value"
)

comparison_2022 = comparison_2022.rename(
    columns={
        2022: "original_value",
        2023: "revised_value"
    }
)

# 16. Calculate differences for matching metrics
comparison_2022["difference"] = (
    comparison_2022["revised_value"]
    - comparison_2022["original_value"]
)

comparison_2022["absolute_difference"] = (
    comparison_2022["difference"].abs()
)

# 17. Identify changed metrics
changed_metrics = comparison_2022.loc[
    comparison_2022["difference"].notna()
    & (comparison_2022["absolute_difference"] > 0.001)
].sort_values(
    by="absolute_difference",
    ascending=False
)

print("\nFY 2022 RESTATEMENT INVESTIGATION:")
print(
    changed_metrics[
        ["original_value", "revised_value", "difference"]
    ].to_string()
)

# 18. Identify metrics without a matching label
unmatched_metrics = comparison_2022.loc[
    comparison_2022[
        ["original_value", "revised_value"]
    ].isna().any(axis=1)
]

print("\nFY 2022 UNMATCHED METRIC LABELS:")
print(
    unmatched_metrics[
        ["original_value", "revised_value"]
    ].to_string()
)

print("\nCHANGED MATCHING METRICS:", len(changed_metrics))
print("UNMATCHED METRIC LABELS:", len(unmatched_metrics))



# 19. Define officially documented FY 2022 adjustments
official_adjustments = {
    "Intangible assets": ("PPA_MONTA_GROUP", 25),
    "Non controlling interests": ("PPA_MONTA_GROUP", 15),
    "Deferred tax liabilities": ("PPA_MONTA_GROUP", 10),
    "Current financial assets": ("IFRS7_RECLASSIFICATION", 444),
    "Other current assets": ("IFRS7_RECLASSIFICATION", -444),
    "Non-current financial liabilities": ("IFRS7_RECLASSIFICATION", 24),
    "Other non-current liabilities": ("IFRS7_RECLASSIFICATION", -24),
    "Current financial liabilities": ("IFRS7_RECLASSIFICATION", 324),
    "Other current liabilities": ("IFRS7_RECLASSIFICATION", -324),
}

# 20. Create the audit dataset
audit_2022 = comparison_2022.reset_index().copy()

audit_2022["reason"] = "REQUIRES_CLASSIFICATION"
audit_2022["verification_status"] = "PENDING"

# 21. Match documented PPA and IFRS 7 adjustments
for metric, (reason, expected_difference) in official_adjustments.items():

    mask = audit_2022["metric"] == metric

    actual_difference = audit_2022.loc[
        mask, "difference"
    ]

    if not actual_difference.empty:
        assert (
            abs(actual_difference.iloc[0] - expected_difference)
            < 0.001
        ), f"Unexpected adjustment for {metric}"

        audit_2022.loc[mask, "reason"] = reason
        audit_2022.loc[
            mask, "verification_status"
        ] = "VERIFIED_OFFICIAL_NOTE"

# 22. Identify derived total and ratio changes
derived_metrics = [
    "Total assets",
    "Total equity and liabilities",
    "Current assets",
    "Noncurrent assets",
    "Equity",
    "Current provisions and liabilities",
    "Non-current provisions and liabilities",
    "Capital employed (total assets - current liabilities)",
    "Equity ratio",
    "ROCE"
]

audit_2022.loc[
    audit_2022["metric"].isin(derived_metrics),
    "reason"
] = "DERIVED_AGGREGATE_OR_RATIO_CHANGE"

audit_2022.loc[
    audit_2022["metric"].isin(derived_metrics),
    "verification_status"
] = "REQUIRES_FORMULA_VALIDATION"

# 23. Flag tax presentation changes for further mapping
tax_labels = [
    "Income tax assets",
    "Income tax liabilities",
    "Current income tax assets",
    "Current income tax liabilities",
    "Non-current income tax assets",
    "Non-current income tax liabilities"
]

audit_2022.loc[
    audit_2022["metric"].isin(tax_labels),
    "reason"
] = "TAX_PRESENTATION_ADJUSTMENT"

audit_2022.loc[
    audit_2022["metric"].isin(tax_labels),
    "verification_status"
] = "REQUIRES_LABEL_MAPPING"

# 24. Record official supporting evidence
audit_2022["evidence_source"] = (
    "DHL Group Annual Report 2023, Note 4 - "
    "Adjustment of prior-year figures"
)

audit_2022["evidence_url"] = (
    "https://reporting-hub.group.dhl.com/2023-fy/en/"
    "consolidated-financial-statements/"
    "notes-to-the-consolidated-financial-statements-of-deutsche-post-ag/"
    "basis-of-preparation/"
)

# 25. Export changed and unmatched metric records
audit_2022 = audit_2022.loc[
    audit_2022["difference"].abs().gt(0.001)
    | audit_2022[["original_value", "revised_value"]]
        .isna().any(axis=1)
].copy()

audit_dir = project_dir / "Data" / "audit"
audit_dir.mkdir(parents=True, exist_ok=True)

audit_path = audit_dir / "bs_fy2022_adjustment_audit.csv"

audit_2022.to_csv(
    audit_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nFY 2022 BALANCE SHEET AUDIT SUMMARY:")
print("Audit records:", len(audit_2022))

print("\nVERIFICATION STATUS:")
print(audit_2022["verification_status"].value_counts())

print("\nREASON SUMMARY:")
print(audit_2022["reason"].value_counts())

print("\nAUDIT EXPORTED:")
print(audit_path)
