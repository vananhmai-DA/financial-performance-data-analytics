
import pandas as pd
from pathlib import Path
import runpy

# 1. Define project directories
project_dir = Path(__file__).resolve().parent.parent
output_dir = project_dir / "Data" / "processed"
output_dir.mkdir(parents=True, exist_ok=True)

# 2. Load extraction and reconciliation results
extraction = runpy.run_path(
    str(project_dir / "src" / "02_extract_annual_pl.py")
)

annual_pl_all = extraction["annual_pl_all"].copy()
reconciliation = extraction["reconciliation"].copy()

# 3. Select the most recent reporting version
# This is a provisional source-selection policy.
clean_pl = (
    annual_pl_all
    .sort_values(
        by=["year", "metric", "source_year"]
    )
    .drop_duplicates(
        subset=["year", "metric"],
        keep="last"
    )
    .copy()
)

# 4. Preserve the selected reporting source
clean_pl = clean_pl.rename(
    columns={
        "value": "selected_value",
        "source_file": "selected_source"
    }
)

# 5. Attach reconciliation and verification information
audit_columns = [
    "year",
    "metric",
    "difference_type",
    "verification_status",
    "reason"
]

clean_pl = clean_pl.merge(
    reconciliation[audit_columns],
    on=["year", "metric"],
    how="left",
    validate="one_to_one"
)

# 6. Identify metrics with only one available source
clean_pl["verification_status"] = (
    clean_pl["verification_status"]
    .fillna("SINGLE_SOURCE")
)

clean_pl["difference_type"] = (
    clean_pl["difference_type"]
    .fillna("NOT_APPLICABLE")
)

clean_pl["reason"] = (
    clean_pl["reason"]
    .fillna("Only one reporting version is available.")
)

# 7. Sort and organize the analytical dataset
clean_pl = clean_pl[
    [
        "year",
        "metric",
        "selected_value",
        "selected_source",
        "source_year",
        "difference_type",
        "verification_status",
        "reason"
    ]
].sort_values(
    by=["year", "metric"]
).reset_index(drop=True)

# 8. Validate data uniqueness and completeness
assert clean_pl.duplicated(
    subset=["year", "metric"]
).sum() == 0

assert clean_pl["selected_value"].notna().all()

# 9. Export the provisional analytical dataset
output_path = (
    output_dir / "annual_pl_2020_2025_provisional.csv"
)

clean_pl.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

# 10. Display dataset summary
print("\nCLEAN P&L DATASET SUMMARY:")
print("Total records:", len(clean_pl))
print("Fiscal years:", sorted(clean_pl["year"].unique()))

print("\nRECORDS BY YEAR:")
print(clean_pl.groupby("year").size())

print("\nVERIFICATION STATUS:")
print(clean_pl["verification_status"].value_counts())

print("\nDATASET EXPORTED:")
print(output_path)


# 11. Identify financial metrics unique to FY 2022
metrics_2022 = set(
    clean_pl.loc[
        clean_pl["year"] == 2022,
        "metric"
    ]
)

metrics_other_years = set(
    clean_pl.loc[
        clean_pl["year"] != 2022,
        "metric"
    ]
)

unique_2022_metrics = (
    metrics_2022 - metrics_other_years
)

print("\nMETRICS UNIQUE TO FY 2022:")
for metric in sorted(unique_2022_metrics):
    print("-", repr(metric))

# 12. Check metrics with inconsistent year coverage
metric_coverage = (
    clean_pl.groupby("metric")["year"]
    .nunique()
    .sort_values()
)

print("\nMETRICS NOT AVAILABLE IN ALL SIX YEARS:")
print(metric_coverage[metric_coverage < 6])

# 13. Display source details for unique FY 2022 metrics
print("\nFY 2022 UNIQUE METRIC SOURCE DETAILS:")
print(
    clean_pl.loc[
        (clean_pl["year"] == 2022)
        & clean_pl["metric"].isin(unique_2022_metrics),
        ["year", "metric", "selected_value", "selected_source"]
    ].to_string(index=False)
)



# 14. Investigate inconsistent financial metric labels
financial_metric_labels = [
    "Net financial income",
    "Net finance costs"
]

financial_metrics_review = annual_pl_all.loc[
    annual_pl_all["metric"].isin(financial_metric_labels),
    [
        "year",
        "metric",
        "value",
        "source_file",
        "source_year"
    ]
].sort_values(
    by=["year", "source_year", "metric"]
)

print("\nFINANCIAL METRIC NAMING INVESTIGATION:")
print(financial_metrics_review.to_string(index=False))

# 15. Identify years containing both metric labels
label_coverage = (
    financial_metrics_review
    .groupby(["year", "metric"])
    .size()
    .unstack(fill_value=0)
)

print("\nMETRIC LABEL COVERAGE BY YEAR:")
print(label_coverage)



# 16. Define provisional metric name harmonization
metric_name_mapping = {
    "Net financial income": "net_finance_costs",
    "Net finance costs": "net_finance_costs"
}

# 17. Preserve the original metric label
annual_pl_all["metric_original"] = annual_pl_all["metric"]

# 18. Create harmonized metric identifiers
annual_pl_all["metric_standard"] = (
    annual_pl_all["metric_original"]
    .replace(metric_name_mapping)
)

# 19. Select the latest source for each harmonized metric-year
harmonized_pl = (
    annual_pl_all
    .sort_values(
        by=["year", "metric_standard", "source_year"]
    )
    .drop_duplicates(
        subset=["year", "metric_standard"],
        keep="last"
    )
    .copy()
)

# 20. Validate the harmonized record count
print("\nHARMONIZED P&L DATASET:")
print("Total records:", len(harmonized_pl))

print("\nRECORDS BY YEAR:")
print(harmonized_pl.groupby("year").size())

assert len(harmonized_pl) == 126, (
    "Unexpected number of records after harmonization."
)

# 21. Document the metric naming adjustment
naming_audit = annual_pl_all.loc[
    annual_pl_all["metric_original"].isin(
        metric_name_mapping.keys()
    ),
    [
        "year",
        "metric_original",
        "metric_standard",
        "value",
        "source_file"
    ]
].copy()

naming_audit["reason"] = (
    "Metric label changed between reporting versions. "
    "FY 2022 values match; accounting definition "
    "requires confirmation."
)

# 22. Export the naming audit
naming_audit.to_csv(
    project_dir / "Data" / "audit"
    / "pl_metric_naming_audit.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nMETRIC NAMING AUDIT EXPORTED.")


# 23. Load the financial metric data dictionary
dictionary_path = (
    project_dir / "Data" / "metadata" / "pl_data_dictionary.csv"
)

data_dictionary = pd.read_csv(dictionary_path)

# 24. Harmonize historical metric labels for dictionary matching
data_dictionary["original_metric"] = (
    data_dictionary["original_metric"].str.strip()
)

# Map the historical label to the current reporting label
historical_metric_mapping = {
    "Net financial income": "Net finance costs"
}

harmonized_pl["dictionary_metric"] = (
    harmonized_pl["metric_original"]
    .replace(historical_metric_mapping)
)

# 25. Join the data dictionary
final_pl = harmonized_pl.merge(
    data_dictionary[
        ["original_metric", "standard_metric", "unit"]
    ],
    left_on="dictionary_metric",
    right_on="original_metric",
    how="left",
    validate="many_to_one"
)

# 26. Check for unclassified financial metrics
missing_mapping = final_pl[
    final_pl["standard_metric"].isna()
]

assert missing_mapping.empty, (
    "Some financial metrics are missing from the data dictionary."
)

# 27. Validate standardized metric-year uniqueness
duplicate_standard_metrics = final_pl.duplicated(
    subset=["year", "standard_metric"]
).sum()

assert duplicate_standard_metrics == 0, (
    "Duplicate standardized metric-year combinations found."
)

# 28. Attach reconciliation information
audit_columns = [
    "year",
    "metric",
    "verification_status",
    "difference_type"
]

final_pl = final_pl.merge(
    reconciliation[audit_columns],
    on=["year", "metric"],
    how="left",
    validate="many_to_one",
    suffixes=("", "_audit")
)

# 29. Preserve the selected source and organize columns
final_pl = final_pl.rename(
    columns={
        "value": "selected_value",
        "source_file": "selected_source"
    }
)

final_pl = final_pl[
    [
        "year",
        "standard_metric",
        "metric_original",
        "selected_value",
        "unit",
        "selected_source",
        "source_year",
        "verification_status",
        "difference_type"
    ]
].sort_values(
    by=["year", "standard_metric"]
).reset_index(drop=True)

# 30. Export the standardized analytical dataset
output_dir = project_dir / "Data" / "processed"
output_dir.mkdir(parents=True, exist_ok=True)

output_path = (
    output_dir / "annual_pl_2020_2025_standardized.csv"
)

final_pl.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

# 31. Display final data validation summary
print("\nSTANDARDIZED ANNUAL P&L SUMMARY:")
print("Total records:", len(final_pl))
print("Unique metrics:", final_pl["standard_metric"].nunique())
print("Unmapped metrics:", len(missing_mapping))
print("Duplicate metric-year records:", duplicate_standard_metrics)

print("\nSTANDARDIZED DATASET EXPORTED:")
print(output_path)
