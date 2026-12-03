
import runpy
from pathlib import Path

import pandas as pd


# 1. Define project directories
project_dir = Path(__file__).resolve().parent.parent
audit_dir = project_dir / "Data" / "audit"
processed_dir = project_dir / "Data" / "processed"

processed_dir.mkdir(parents=True, exist_ok=True)

# 2. Load extracted Balance Sheet records
extraction = runpy.run_path(
    str(project_dir / "src" / "06_extract_balance_sheet.py")
)

balance_sheet_all = extraction["balance_sheet_all"].copy()

# 3. Load documented reconciliation audit
audit_path = audit_dir / "bs_source_reconciliation_2020_2025.csv"
bs_audit = pd.read_csv(audit_path)

# 4. Select the latest reporting version for each year
latest_sources = (
    balance_sheet_all.groupby("year")["source_year"]
    .max()
    .rename("selected_source_year")
    .reset_index()
)

clean_bs = balance_sheet_all.merge(
    latest_sources,
    on="year",
    how="inner",
    validate="many_to_one"
)

clean_bs = clean_bs.loc[
    clean_bs["source_year"] == clean_bs["selected_source_year"]
].copy()

# 5. Verify metric-year uniqueness
assert not clean_bs.duplicated(
    subset=["year", "metric"]
).any(), "Duplicate metric-year combinations detected."

# 6. Attach reconciliation documentation
audit_columns = [
    "year",
    "metric",
    "verification_status",
    "reason",
    "reason_detail",
    "evidence_source",
    "evidence_url"
]

clean_bs = clean_bs.merge(
    bs_audit[audit_columns],
    on=["year", "metric"],
    how="left",
    validate="one_to_one"
)

# 7. Classify records without matching audit pairs
clean_bs["verification_status"] = (
    clean_bs["verification_status"]
    .fillna("NO_MATCHING_SOURCE_COMPARISON")
)

clean_bs["reason"] = clean_bs["reason"].fillna(
    "NO_COMPARABLE_METRIC_LABEL"
)

clean_bs["reason_detail"] = clean_bs["reason_detail"].fillna(
    "No matching metric-year pair was available in the "
    "source reconciliation audit. This does not necessarily "
    "mean only one source exists."
)

# 8. Preserve original metric labels and values
clean_bs = clean_bs.rename(
    columns={
        "metric": "metric_original",
        "value": "selected_value",
        "source_file": "selected_source"
    }
)

# 9. Assign reporting units
ratio_metrics = {
    "Equity ratio",
    "Net gearing",
    "ROCE"
}

multiple_metrics = {
    "Net debt/EBITDA"
}

clean_bs["unit"] = "EUR million"

clean_bs.loc[
    clean_bs["metric_original"].isin(ratio_metrics),
    "unit"
] = "ratio"

clean_bs.loc[
    clean_bs["metric_original"].isin(multiple_metrics),
    "unit"
] = "multiple"

# 10. Classify metric categories
performance_metrics = {
    "EBIT",
    "ROCE",
    "Capital employed (total assets - current liabilities)"
}

financial_ratios = ratio_metrics | multiple_metrics

clean_bs["metric_category"] = "balance_sheet"

clean_bs.loc[
    clean_bs["metric_original"].isin(performance_metrics),
    "metric_category"
] = "performance_metric"

clean_bs.loc[
    clean_bs["metric_original"].isin(financial_ratios),
    "metric_category"
] = "financial_ratio"

# 11. Organize the analytical dataset
clean_bs = clean_bs[
    [
        "year",
        "metric_original",
        "selected_value",
        "unit",
        "metric_category",
        "selected_source",
        "source_year",
        "verification_status",
        "reason",
        "reason_detail",
        "evidence_source",
        "evidence_url"
    ]
].sort_values(
    ["year", "metric_original"]
).reset_index(drop=True)

# 12. Validate the accounting equation
totals = clean_bs.loc[
    clean_bs["metric_original"].isin([
        "Total assets",
        "Total equity and liabilities"
    ])
].pivot(
    index="year",
    columns="metric_original",
    values="selected_value"
)

totals["difference"] = (
    totals["Total assets"]
    - totals["Total equity and liabilities"]
)

totals["validation_passed"] = (
    totals["difference"].abs() <= 0.001
)

assert totals["validation_passed"].all(), (
    "Balance Sheet accounting validation failed."
)

# 13. Validate essential dataset fields
required_columns = [
    "year",
    "metric_original",
    "selected_value",
    "unit",
    "selected_source",
    "verification_status"
]

assert clean_bs[required_columns].notna().all().all(), (
    "Missing essential dataset values."
)

assert set(clean_bs["year"]) == set(range(2020, 2026)), (
    "Unexpected year coverage."
)

# 14. Display dataset summary
print("\nCLEAN BALANCE SHEET SUMMARY:")
print("Total records:", len(clean_bs))

print("\nRECORDS BY YEAR:")
print(clean_bs.groupby("year").size())

print("\nSELECTED REPORTING SOURCES:")
print(
    clean_bs[
        ["year", "selected_source"]
    ].drop_duplicates().to_string(index=False)
)

print("\nACCOUNTING EQUATION VALIDATION:")
print(totals.to_string())

print("\nVERIFICATION STATUS SUMMARY:")
print(clean_bs["verification_status"].value_counts())

print("\nMETRIC CATEGORY SUMMARY:")
print(clean_bs["metric_category"].value_counts())

# 15. Export provisional clean dataset
output_path = (
    processed_dir / "annual_bs_2020_2025_provisional.csv"
)

clean_bs.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nPROVISIONAL BALANCE SHEET EXPORTED:")
print(output_path)


# 16. Investigate records without matching source comparisons
unmatched_mask = (
    clean_bs["verification_status"]
    == "NO_MATCHING_SOURCE_COMPARISON"
)

unmatched_bs = clean_bs.loc[unmatched_mask].copy()

# 17. Count source versions for each original metric-year pair
source_coverage = (
    balance_sheet_all
    .groupby(["year", "metric"])["source_year"]
    .nunique()
    .rename("source_version_count")
    .reset_index()
)

unmatched_bs = unmatched_bs.merge(
    source_coverage,
    left_on=["year", "metric_original"],
    right_on=["year", "metric"],
    how="left",
    validate="one_to_one"
)

# 18. Classify the source comparison situation
unmatched_bs["comparison_category"] = (
    unmatched_bs["source_version_count"].apply(
        lambda count: (
            "SINGLE_SOURCE_VERSION"
            if count == 1
            else "MULTIPLE_SOURCES_WITHOUT_AUDIT_MATCH"
        )
    )
)

# 19. Display investigation results
print("\nUNMATCHED SOURCE INVESTIGATION:")
print(
    unmatched_bs["comparison_category"].value_counts()
)

print("\nUNMATCHED RECORDS BY YEAR:")
print(
    unmatched_bs.groupby(
        ["year", "comparison_category"]
    ).size().unstack(fill_value=0)
)

print("\nFY 2022 UNMATCHED METRICS:")
print(
    unmatched_bs.loc[
        unmatched_bs["year"] == 2022,
        [
            "metric_original",
            "source_version_count",
            "comparison_category"
        ]
    ].to_string(index=False)
)


# 20. Classify unmatched records by source availability
single_source_mask = (
    clean_bs["verification_status"]
    == "NO_MATCHING_SOURCE_COMPARISON"
)

clean_bs.loc[
    single_source_mask, "verification_status"
] = "SINGLE_SOURCE_AVAILABLE"

clean_bs.loc[
    single_source_mask, "reason"
] = "ONLY_ONE_COMPARABLE_SOURCE_VERSION"

clean_bs.loc[
    single_source_mask, "reason_detail"
] = (
    "Only one reporting version with this metric label "
    "is available in the extracted dataset. "
    "No cross-version value comparison was possible."
)

# 21. Identify FY 2022 tax presentation changes
tax_metrics_2022 = {
    "Current income tax assets",
    "Current income tax liabilities",
    "Non-current income tax assets",
    "Non-current income tax liabilities"
}

tax_mask = (
    (clean_bs["year"] == 2022)
    & clean_bs["metric_original"].isin(tax_metrics_2022)
)

assert tax_mask.sum() == 4, (
    "Expected four FY 2022 tax presentation records."
)

clean_bs.loc[
    tax_mask, "verification_status"
] = "PRESENTATION_CHANGE_DOCUMENTED"

clean_bs.loc[
    tax_mask, "reason"
] = "INCOME_TAX_PRESENTATION_CHANGE"

clean_bs.loc[
    tax_mask, "reason_detail"
] = (
    "The FY 2023 Statbook presents FY 2022 income tax "
    "assets and liabilities using current and non-current "
    "categories. The FY 2022 Statbook uses broader income "
    "tax labels. These figures are not directly comparable "
    "by metric name and must not be treated as simple renames."
)

clean_bs.loc[
    tax_mask, "evidence_source"
] = "DHL Statbooks FY 2022 and FY 2023"

# 22. Validate the revised classifications
assert not (
    clean_bs["verification_status"]
    == "NO_MATCHING_SOURCE_COMPARISON"
).any(), "Unclassified source records remain."

print("\nUPDATED SOURCE CLASSIFICATION:")
print(clean_bs["verification_status"].value_counts())

print("\nFY 2022 TAX PRESENTATION RECORDS:")
print(
    clean_bs.loc[
        tax_mask,
        [
            "year",
            "metric_original",
            "selected_value",
            "verification_status"
        ]
    ].to_string(index=False)
)

# 23. Re-export the updated provisional dataset
clean_bs.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nUPDATED PROVISIONAL DATASET EXPORTED:")
print(output_path)


# 24. Create the initial Balance Sheet data dictionary
import re


def standardize_metric_name(metric):
    special_names = {
        "PPE": "property_plant_equipment",
        "EBIT": "ebit",
        "ROCE": "roce",
        "Net debt/EBITDA": "net_debt_to_ebitda",
        "Equity ratio": "equity_ratio",
        "Net gearing": "net_gearing"
    }

    if metric in special_names:
        return special_names[metric]

    name = metric.lower()
    name = name.replace("non-current", "noncurrent")
    name = name.replace("full time", "full_time")
    name = re.sub(r"[^a-z0-9]+", "_", name)

    return name.strip("_")


# 25. Build metric-level metadata
bs_dictionary = (
    clean_bs.groupby("metric_original")
    .agg(
        unit=("unit", "first"),
        metric_category=("metric_category", "first"),
        first_year=("year", "min"),
        last_year=("year", "max"),
        years_available=("year", "nunique")
    )
    .reset_index()
)

bs_dictionary["standard_metric"] = (
    bs_dictionary["metric_original"]
    .apply(standardize_metric_name)
)

# 26. Identify metrics with incomplete historical coverage
bs_dictionary["mapping_review_status"] = (
    bs_dictionary["years_available"].apply(
        lambda count: (
            "REVIEW_HISTORICAL_COMPARABILITY"
            if count < 6
            else "PENDING_DICTIONARY_REVIEW"
        )
    )
)

# 27. Validate dictionary uniqueness
assert not bs_dictionary["standard_metric"].duplicated().any(), (
    "Duplicate standardized metric identifiers found."
)

# 28. Organize dictionary columns
bs_dictionary = bs_dictionary[
    [
        "metric_original",
        "standard_metric",
        "unit",
        "metric_category",
        "first_year",
        "last_year",
        "years_available",
        "mapping_review_status"
    ]
].sort_values("standard_metric")

# 29. Export the initial data dictionary
metadata_dir = project_dir / "Data" / "metadata"
metadata_dir.mkdir(parents=True, exist_ok=True)

dictionary_path = metadata_dir / "bs_data_dictionary.csv"

bs_dictionary.to_csv(
    dictionary_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nBALANCE SHEET DATA DICTIONARY SUMMARY:")
print("Unique metric labels:", len(bs_dictionary))
print(
    "Incomplete historical coverage:",
    (bs_dictionary["years_available"] < 6).sum()
)

print("\nMETRICS REQUIRING HISTORICAL REVIEW:")
print(
    bs_dictionary.loc[
        bs_dictionary["years_available"] < 6,
        [
            "metric_original",
            "standard_metric",
            "years_available",
            "first_year",
            "last_year"
        ]
    ].to_string(index=False)
)

print("\nDATA DICTIONARY EXPORTED:")
print(dictionary_path)


# 24. Create the initial Balance Sheet data dictionary
import re


def standardize_metric_name(metric):
    special_names = {
        "PPE": "property_plant_equipment",
        "EBIT": "ebit",
        "ROCE": "roce",
        "Net debt/EBITDA": "net_debt_to_ebitda",
        "Equity ratio": "equity_ratio",
        "Net gearing": "net_gearing"
    }

    if metric in special_names:
        return special_names[metric]

    name = metric.lower()
    name = name.replace("non-current", "noncurrent")
    name = name.replace("full time", "full_time")
    name = re.sub(r"[^a-z0-9]+", "_", name)

    return name.strip("_")


# 25. Build metric-level metadata
bs_dictionary = (
    clean_bs.groupby("metric_original")
    .agg(
        unit=("unit", "first"),
        metric_category=("metric_category", "first"),
        first_year=("year", "min"),
        last_year=("year", "max"),
        years_available=("year", "nunique")
    )
    .reset_index()
)

bs_dictionary["standard_metric"] = (
    bs_dictionary["metric_original"]
    .apply(standardize_metric_name)
)

# 26. Identify metrics with incomplete historical coverage
bs_dictionary["mapping_review_status"] = (
    bs_dictionary["years_available"].apply(
        lambda count: (
            "REVIEW_HISTORICAL_COMPARABILITY"
            if count < 6
            else "PENDING_DICTIONARY_REVIEW"
        )
    )
)

# 27. Validate dictionary uniqueness
assert not bs_dictionary["standard_metric"].duplicated().any(), (
    "Duplicate standardized metric identifiers found."
)

# 28. Organize dictionary columns
bs_dictionary = bs_dictionary[
    [
        "metric_original",
        "standard_metric",
        "unit",
        "metric_category",
        "first_year",
        "last_year",
        "years_available",
        "mapping_review_status"
    ]
].sort_values("standard_metric")

# 29. Export the initial data dictionary
metadata_dir = project_dir / "Data" / "metadata"
metadata_dir.mkdir(parents=True, exist_ok=True)

dictionary_path = metadata_dir / "bs_data_dictionary.csv"

bs_dictionary.to_csv(
    dictionary_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nBALANCE SHEET DATA DICTIONARY SUMMARY:")
print("Unique metric labels:", len(bs_dictionary))
print(
    "Incomplete historical coverage:",
    (bs_dictionary["years_available"] < 6).sum()
)

print("\nMETRICS REQUIRING HISTORICAL REVIEW:")
print(
    bs_dictionary.loc[
        bs_dictionary["years_available"] < 6,
        [
            "metric_original",
            "standard_metric",
            "years_available",
            "first_year",
            "last_year"
        ]
    ].to_string(index=False)
)

print("\nDATA DICTIONARY EXPORTED:")
print(dictionary_path)


# 30. Define historical comparability classifications
historical_notes = {
    "Income tax assets": (
        "HISTORICAL_PRESENTATION",
        "Reported under the historical income tax asset "
        "presentation for FY 2020-2021. Not directly "
        "equivalent to current income tax assets in "
        "later reporting periods."
    ),
    "Income tax liabilities": (
        "HISTORICAL_PRESENTATION",
        "Reported under the historical income tax liability "
        "presentation for FY 2020-2021. Not directly "
        "equivalent to current income tax liabilities "
        "in later reporting periods."
    ),
    "Current income tax assets": (
        "REVISED_PRESENTATION",
        "Current income tax assets are separately reported "
        "from FY 2022 in the selected reporting versions."
    ),
    "Current income tax liabilities": (
        "REVISED_PRESENTATION",
        "Current income tax liabilities are separately reported "
        "from FY 2022 in the selected reporting versions."
    ),
    "Non-current income tax assets": (
        "REVISED_PRESENTATION",
        "Non-current income tax assets are separately "
        "reported from FY 2022 in the selected versions."
    ),
    "Non-current income tax liabilities": (
        "REVISED_PRESENTATION",
        "Non-current income tax liabilities are separately "
        "reported from FY 2022 in the selected versions."
    ),
    "EBIT": (
        "REPORTED_IN_OTHER_STATEMENT",
        "EBIT is a performance metric and is available "
        "in the Income Statement dataset for later years. "
        "It is not a Balance Sheet line item."
    ),
    "ROCE": (
        "LIMITED_SHEET_COVERAGE",
        "ROCE appears in the Balance Sheet worksheet "
        "for FY 2020-2022 only. Later-year availability "
        "in other sources requires separate verification."
    ),
    "Capital employed (total assets - current liabilities)": (
        "LIMITED_SHEET_COVERAGE",
        "Capital employed appears in the Balance Sheet "
        "worksheet for FY 2020-2022 only. "
        "Do not assume that later-year values are unavailable "
        "without checking other reporting sources."
    )
}

# 31. Assign comparability status and notes
bs_dictionary["comparability_status"] = "CONTINUOUS"
bs_dictionary["comparability_note"] = (
    "The metric is available under the same label "
    "in all six selected reporting years. "
    "This does not independently confirm unchanged definitions."
)

for metric, (status, note) in historical_notes.items():
    mask = bs_dictionary["metric_original"] == metric

    assert mask.sum() == 1, (
        f"Missing or duplicated dictionary metric: {metric}"
    )

    bs_dictionary.loc[
        mask, "comparability_status"
    ] = status

    bs_dictionary.loc[
        mask, "comparability_note"
    ] = note

# 32. Validate classification completeness
assert bs_dictionary["comparability_status"].notna().all()
assert bs_dictionary["comparability_note"].notna().all()

# 33. Export the updated dictionary
bs_dictionary.to_csv(
    dictionary_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nBALANCE SHEET COMPARABILITY SUMMARY:")
print(
    bs_dictionary["comparability_status"].value_counts()
)

print("\nHISTORICAL COMPARABILITY NOTES:")
print(
    bs_dictionary.loc[
        bs_dictionary["comparability_status"] != "CONTINUOUS",
        [
            "metric_original",
            "comparability_status",
            "comparability_note"
        ]
    ].to_string(index=False)
)

print("\nUPDATED DATA DICTIONARY EXPORTED:")
print(dictionary_path)


# 34. Merge the Data Dictionary into the Balance Sheet dataset
dictionary_columns = [
    "metric_original",
    "standard_metric",
    "comparability_status",
    "comparability_note"
]

standardized_bs = clean_bs.merge(
    bs_dictionary[dictionary_columns],
    on="metric_original",
    how="left",
    validate="many_to_one"
)

# 35. Validate dictionary mapping completeness
missing_mappings = standardized_bs[
    standardized_bs["standard_metric"].isna()
]

assert missing_mappings.empty, (
    "Some Balance Sheet metrics are missing "
    "from the Data Dictionary."
)

# 36. Validate standardized metric-year uniqueness
duplicate_count = standardized_bs.duplicated(
    subset=["year", "standard_metric"]
).sum()

assert duplicate_count == 0, (
    "Duplicate standardized metric-year records found."
)

# 37. Validate essential metadata
required_metadata = [
    "standard_metric",
    "unit",
    "metric_category",
    "comparability_status",
    "comparability_note",
    "verification_status"
]

assert standardized_bs[required_metadata].notna().all().all(), (
    "Missing standardized Balance Sheet metadata."
)

# 38. Organize the standardized dataset
standardized_bs = standardized_bs[
    [
        "year",
        "standard_metric",
        "metric_original",
        "selected_value",
        "unit",
        "metric_category",
        "comparability_status",
        "comparability_note",
        "selected_source",
        "source_year",
        "verification_status",
        "reason",
        "reason_detail",
        "evidence_source",
        "evidence_url"
    ]
].sort_values(
    ["year", "standard_metric"]
).reset_index(drop=True)

# 39. Validate record preservation
assert len(standardized_bs) == len(clean_bs), (
    "Record count changed during standardization."
)

assert len(standardized_bs) == 263, (
    "Unexpected standardized dataset size."
)

# 40. Export standardized Balance Sheet
standardized_path = (
    processed_dir
    / "annual_bs_2020_2025_standardized.csv"
)

standardized_bs.to_csv(
    standardized_path,
    index=False,
    encoding="utf-8-sig"
)

# 41. Display validation summary
print("\nSTANDARDIZED BALANCE SHEET SUMMARY:")
print("Total records:", len(standardized_bs))
print(
    "Unique standardized metrics:",
    standardized_bs["standard_metric"].nunique()
)
print("Missing mappings:", len(missing_mappings))
print("Duplicate metric-year records:", duplicate_count)

print("\nRECORDS BY YEAR:")
print(standardized_bs.groupby("year").size())

print("\nCOMPARABILITY STATUS SUMMARY:")
print(
    standardized_bs["comparability_status"]
    .value_counts()
)

print("\nSTANDARDIZED BALANCE SHEET EXPORTED:")
print(standardized_path)
