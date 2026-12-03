
import re
from pathlib import Path

import pandas as pd


# 1. Define project directories
project_dir = Path(__file__).resolve().parent.parent
statbook_dir = project_dir / "Data" / "Statbook"
audit_dir = project_dir / "Data" / "audit"

audit_dir.mkdir(parents=True, exist_ok=True)


# 2. Find all Excel Statbooks
statbook_files = sorted(statbook_dir.glob("*.xlsx"))

if not statbook_files:
    raise FileNotFoundError("No Statbook files found.")

print("STATBOOK FILES FOUND:", len(statbook_files))


# 3. Initialize a list for extracted records
all_records = []


# 4. Extract annual P&L observations from each Statbook
for file_path in statbook_files:

    print(f"\nProcessing: {file_path.name}")

    df = pd.read_excel(
        file_path,
        sheet_name="P&L",
        header=None
    )

    fiscal_year_columns = {}

    # Identify fiscal-year columns
    for col in df.columns:
        header = str(df.iloc[1, col]).strip()

        if re.fullmatch(r"FY\s+20\d{2}", header):
            year = int(header.split()[-1])

            if 2020 <= year <= 2025:
                fiscal_year_columns[col] = year

    print("Fiscal years found:", fiscal_year_columns)

    # Extract financial metrics
    for col, year in fiscal_year_columns.items():

        temp = df.iloc[2:, [0, col]].copy()
        temp.columns = ["metric", "value"]

        # Remove missing metric names
        temp = temp.dropna(subset=["metric"])
        temp["metric"] = temp["metric"].astype(str).str.strip()

        # Convert reported values to numeric
        temp["value"] = pd.to_numeric(
            temp["value"],
            errors="coerce"
        )

        # Remove non-numeric rows and footnotes
        temp = temp.dropna(subset=["value"])

        # Preserve fiscal year and source information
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
annual_pl_all = pd.concat(
    all_records,
    ignore_index=True
)

print("\nEXTRACTION SUMMARY:")
print("Total records:", len(annual_pl_all))

print("\nRECORDS BY YEAR:")
print(annual_pl_all.groupby("year").size())


# 6. Validate source-level uniqueness
duplicate_sources = annual_pl_all.duplicated(
    subset=["year", "metric", "source_file"]
).sum()

assert duplicate_sources == 0, (
    "Duplicate metric-year-source records found."
)


# 7. Sort observations by reporting version
source_sorted = annual_pl_all.sort_values(
    by=["year", "metric", "source_year"]
).copy()


# 8. Assign reporting version numbers
source_sorted["version"] = (
    source_sorted.groupby(
        ["year", "metric"]
    ).cumcount() + 1
)


# 9. Validate the number of reporting versions
max_versions = source_sorted["version"].max()

assert max_versions <= 2, (
    "More than two reporting versions detected."
)


# 10. Create a comparison table
reconciliation = source_sorted.pivot(
    index=["year", "metric"],
    columns="version",
    values="value"
).rename(
    columns={
        1: "original_value",
        2: "later_value"
    }
).reset_index()


# 11. Keep metrics reported in two sources
reconciliation = reconciliation.dropna(
    subset=["original_value", "later_value"]
).copy()


# 12. Retrieve source filenames
source_details = source_sorted.pivot(
    index=["year", "metric"],
    columns="version",
    values="source_file"
).rename(
    columns={
        1: "original_source",
        2: "later_source"
    }
).reset_index()

reconciliation = reconciliation.merge(
    source_details,
    on=["year", "metric"],
    how="left",
    validate="one_to_one"
)


# 13. Calculate reported differences
reconciliation["difference"] = (
    reconciliation["later_value"]
    - reconciliation["original_value"]
)

reconciliation["absolute_difference"] = (
    reconciliation["difference"].abs()
)


# 14. Identify exact matches
reconciliation["difference_type"] = (
    "REQUIRES_INVESTIGATION"
)

exact_match = (
    reconciliation["absolute_difference"] < 1e-6
)

reconciliation.loc[
    exact_match, "difference_type"
] = "EXACT_MATCH"


# 15. Identify rounding-compatible differences
# Classification is preliminary until source verification.

ratio_metrics = [
    "EBIT margin (in%)",
    "Tax rate (in %)"
]

eps_metrics = [
    "Basic EPS"
]

is_ratio = reconciliation["metric"].isin(ratio_metrics)
is_eps = reconciliation["metric"].isin(eps_metrics)
is_other = ~(is_ratio | is_eps)

# Whole-number rounding for monetary and count metrics
whole_number_match = (
    reconciliation["later_value"].round(0)
    == reconciliation["original_value"]
)

# Two-decimal rounding for earnings per share
eps_rounding_match = (
    reconciliation["later_value"].round(2)
    == reconciliation["original_value"].round(2)
)

# Three-decimal comparison for reported ratios
ratio_rounding_match = (
    reconciliation["later_value"].round(3)
    == reconciliation["original_value"].round(3)
)

rounding_compatible = (
    (is_other & whole_number_match)
    | (is_eps & eps_rounding_match)
    | (is_ratio & ratio_rounding_match)
)

reconciliation.loc[
    ~exact_match & rounding_compatible,
    "difference_type"
] = "ROUNDING_COMPATIBLE"


# 16. Initialize audit documentation
reconciliation["reason"] = "Requires investigation."
reconciliation["evidence_source"] = ""
reconciliation["verification_status"] = "PENDING"


# 17. Document exact matches
reconciliation.loc[
    exact_match, "reason"
] = (
    "Values match exactly across both reporting versions."
)

reconciliation.loc[
    exact_match, "verification_status"
] = "VERIFIED_BY_COMPARISON"


# 18. Document rounding-compatible differences
rounding_rows = (
    reconciliation["difference_type"]
    == "ROUNDING_COMPATIBLE"
)

reconciliation.loc[
    rounding_rows, "reason"
] = (
    "The difference is compatible with numerical "
    "rounding. No underlying restatement has been confirmed."
)

reconciliation.loc[
    rounding_rows, "verification_status"
] = "PRELIMINARY"


# 19. Verify FY 2023 prior-year adjustments
# Reference: DHL Group Annual Report 2024, Note 4
# Adjustment of prior-year figures - Income Statement

official_adjustments_2023 = {
    "Depreciation, amortization and impairment loss": (-4477, -4479),
    "Profit from operating activities (EBIT)": (6345, 6343),
    "Net finance costs": (-829, -830),
    "Profit before income taxes (EBT)": (5516, 5513),
    "Income taxes": (-1581, -1580),
    "Consolidated net profit for the period": (3935, 3933),
    "Net profit attributable to DPAG shareholders": (3677, 3675)
}

evidence_url = (
    "https://reporting-hub.group.dhl.com/2024-fy/en/"
    "consolidated-financial-statements/"
    "notes-to-the-consolidated-financial-statements-of-deutsche-post-ag/"
    "basis-of-preparation/"
)

verified_count = 0

for metric, (official_original, official_adjusted) in (
    official_adjustments_2023.items()
):

    mask = (
        (reconciliation["year"] == 2023)
        & (reconciliation["metric"] == metric)
    )

    # Ensure exactly one matching record exists
    assert mask.sum() == 1, (
        f"Expected one record for: {metric}"
    )

    record = reconciliation.loc[mask].iloc[0]

    # Validate the original and adjusted values
    assert (
        abs(record["original_value"] - official_original)
        < 1e-6
    )

    assert (
        abs(record["later_value"] - official_adjusted)
        < 1e-6
    )

    # Record the verified prior-year adjustment
    reconciliation.loc[
        mask, "difference_type"
    ] = "VERIFIED_PRIOR_YEAR_ADJUSTMENT"

    reconciliation.loc[mask, "reason"] = (
        "FY 2023 figures were adjusted following "
        "the final purchase price allocation for "
        "MNG Kargo and DHL Logistics. "
        "The adjustment is confirmed in the "
        "FY 2024 Annual Report."
    )

    reconciliation.loc[
        mask, "evidence_source"
    ] = evidence_url

    reconciliation.loc[
        mask, "verification_status"
    ] = "VERIFIED_AGAINST_REPORT"

    verified_count += 1

print("\nOFFICIAL SOURCE VERIFICATION:")
print("FY 2023 adjustments verified:", verified_count)


# 20. Document unresolved FY 2024 reporting differences
pending_metrics_2024 = [
    "Other operating income",
    "Profit before income taxes (EBT)"
]

pending_mask = (
    (reconciliation["year"] == 2024)
    & reconciliation["metric"].isin(pending_metrics_2024)
)

# Verify that both expected discrepancies exist
assert pending_mask.sum() == 2, (
    "Expected two FY 2024 discrepancies."
)

reconciliation.loc[
    pending_mask, "reason"
] = (
    "The FY 2024 comparative figure differs between "
    "the 2024 and 2025 reporting versions. "
    "DHL introduced commercial rounding in 2025. "
    "The specific cause of this discrepancy "
    "has not been fully established."
)

reconciliation.loc[
    pending_mask, "evidence_source"
] = (
    "DHL Group Annual Reports 2024 and 2025, "
    "Consolidated Income Statements"
)

reconciliation.loc[
    pending_mask, "verification_status"
] = "PENDING_CAUSE_CONFIRMATION"


# 21. Display reconciliation summary
print("\nRECONCILIATION SUMMARY:")
print("Metrics compared:", len(reconciliation))

print("\nDIFFERENCE CLASSIFICATION:")
print(reconciliation["difference_type"].value_counts())

print("\nVERIFICATION STATUS:")
print(reconciliation["verification_status"].value_counts())


# 22. Display records requiring further review
review_statuses = [
    "PENDING",
    "PENDING_CAUSE_CONFIRMATION",
    "SOURCE_REVIEW_REQUIRED"
]

records_for_review = reconciliation.loc[
    reconciliation["verification_status"].isin(
        review_statuses
    )
]

print("\nRECORDS REQUIRING REVIEW:")
print(
    records_for_review[
        [
            "year",
            "metric",
            "original_value",
            "later_value",
            "difference",
            "difference_type",
            "reason",
            "verification_status"
        ]
    ].to_string(index=False)
)


# 23. Export the reconciliation audit
output_path = (
    audit_dir / "pl_source_reconciliation.csv"
)

reconciliation.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nRECONCILIATION FILE EXPORTED:")
print(output_path)
print("Records exported:", len(reconciliation))
