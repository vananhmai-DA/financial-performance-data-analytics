
import runpy
from pathlib import Path

import pandas as pd


# 1. DEFINE PROJECT DIRECTORIES


project_dir = Path(__file__).resolve().parent.parent

src_dir = project_dir / "src"
processed_dir = project_dir / "Data" / "processed"
metadata_dir = project_dir / "Data" / "metadata"
audit_dir = project_dir / "Data" / "audit"

processed_dir.mkdir(parents=True, exist_ok=True)
metadata_dir.mkdir(parents=True, exist_ok=True)


# 2. LOAD EXTRACTED CASH FLOW DATA


processing_dir = Path(__file__).resolve().parent

extraction = runpy.run_path(
    str(processing_dir / "11_extract_cash_flow.py")
)

cash_flow_all = extraction["cash_flow_all"].copy()



# 3. LOAD DOCUMENTED RECONCILIATION AUDIT


audit_path = (
    audit_dir
    / "cf_source_reconciliation_2020_2025.csv"
)

if not audit_path.exists():
    raise FileNotFoundError(
        f"Cash Flow reconciliation audit not found: {audit_path}"
    )

cf_audit = pd.read_csv(audit_path)

assert not cf_audit.duplicated(
    subset=["year", "metric"]
).any(), (
    "Duplicate Cash Flow reconciliation records found."
)



# 4. SELECT THE LATEST AVAILABLE REPORTING SOURCE


clean_cf = (
    cash_flow_all
    .sort_values(
        ["year", "metric", "source_year"]
    )
    .drop_duplicates(
        subset=["year", "metric"],
        keep="last"
    )
    .copy()
)

clean_cf = clean_cf.rename(
    columns={
        "metric": "metric_original",
        "value": "selected_value",
        "source_file": "selected_source"
    }
)


# 5. ATTACH SOURCE RECONCILIATION INFORMATION


audit_columns = [
    "year",
    "metric",
    "original_value",
    "revised_value",
    "difference",
    "verification_status",
    "reason",
    "reason_detail",
    "evidence_source",
    "evidence_url"
]

clean_cf = clean_cf.merge(
    cf_audit[audit_columns].rename(
        columns={"metric": "metric_original"}
    ),
    on=["year", "metric_original"],
    how="left",
    validate="one_to_one"
)



# 6. IDENTIFY SINGLE-SOURCE OBSERVATIONS


single_source_mask = (
    clean_cf["verification_status"].isna()
)

clean_cf.loc[
    single_source_mask,
    "verification_status"
] = "SINGLE_SOURCE_AVAILABLE"

clean_cf.loc[
    single_source_mask,
    "reason"
] = "NO_COMPARABLE_SOURCE_VERSION"

clean_cf.loc[
    single_source_mask,
    "reason_detail"
] = (
    "Only one reporting version containing this "
    "metric-year observation was extracted. "
    "Cross-version numerical reconciliation "
    "could not be performed."
)


# 7. DEFINE STANDARDIZED FINANCIAL METRICS


metric_definitions = {
    "EBIT": (
        "ebit",
        "performance_metric",
        "Earnings before interest and taxes."
    ),

    "Depreciation/amortization": (
        "depreciation_amortization",
        "operating_cash_flow_component",
        "Depreciation and amortization added back "
        "in DHL's operating cash flow reconciliation."
    ),

    "Change in provisions": (
        "change_in_provisions",
        "operating_cash_flow_component",
        "Change in provisions included in the "
        "operating cash flow reconciliation."
    ),

    "Income taxes paid": (
        "income_taxes_paid",
        "operating_cash_flow_component",
        "Cash payments for income taxes, reported "
        "using DHL's cash flow sign convention."
    ),

    "Other": (
        "other_operating_adjustments",
        "operating_cash_flow_component",
        "Other adjustments included in the "
        "operating cash flow reconciliation."
    ),

    "Operating cash flow before changes in WC": (
        "operating_cf_before_wc",
        "operating_cash_flow_subtotal",
        "Operating cash flow before movements "
        "in working capital."
    ),

    "Changes in Working Capital": (
        "changes_in_working_capital",
        "operating_cash_flow_component",
        "Cash flow impact of working capital changes."
    ),

    "Operating cash flow after changes in WC": (
        "operating_cf_after_wc",
        "operating_cash_flow_subtotal",
        "Operating cash flow after changes "
        "in working capital."
    ),

    "Net capex 1)": (
        "net_capex",
        "free_cash_flow_component",
        "Cash paid to acquire property, plant, "
        "equipment and intangible assets, "
        "net of disposal proceeds."
    ),

    "Net Cash for Leases 2)": (
        "net_cash_for_leases",
        "free_cash_flow_component",
        "Lease liability repayments and "
        "interest expense on leases."
    ),

    "Net M&A 3)": (
        "net_ma",
        "free_cash_flow_component",
        "Cash paid for acquisitions of subsidiaries "
        "and other business units, net of "
        "disposal proceeds."
    ),

    "Net interest 4)": (
        "net_interest",
        "free_cash_flow_component",
        "Interest paid and received, excluding "
        "interest costs on leases."
    ),

    "Free Cash Flow": (
        "free_cash_flow",
        "free_cash_flow_subtotal",
        "DHL's reported Free Cash Flow after "
        "operating cash flow, net capex, lease "
        "cash flows, net M&A and net interest."
    )
}


# 8. BUILD CASH FLOW DATA DICTIONARY


dictionary_records = []

for metric, definition in metric_definitions.items():

    dictionary_records.append({
        "metric_original": metric,
        "standard_metric": definition[0],
        "unit": "EUR million",
        "metric_category": definition[1],
        "metric_definition": definition[2]
    })

cf_dictionary = pd.DataFrame(dictionary_records)



# 9. CALCULATE HISTORICAL DATA COVERAGE


coverage = (
    clean_cf.groupby("metric_original")["year"]
    .agg(
        first_year="min",
        last_year="max",
        years_available="nunique"
    )
    .reset_index()
)

cf_dictionary = cf_dictionary.merge(
    coverage,
    on="metric_original",
    how="left",
    validate="one_to_one"
)

cf_dictionary["comparability_status"] = "CONTINUOUS_LABEL"

cf_dictionary["comparability_note"] = (
    "This metric is available under the same label "
    "in all six selected fiscal years. Matching "
    "labels do not independently establish "
    "unchanged accounting definitions."
)


# 10. VALIDATE DATA DICTIONARY COMPLETENESS


observed_metrics = set(clean_cf["metric_original"])
defined_metrics = set(cf_dictionary["metric_original"])

assert observed_metrics == defined_metrics, (
    "Cash Flow metric definitions are incomplete."
)

assert (
    cf_dictionary["years_available"] == 6
).all(), (
    "Some Cash Flow metrics lack six-year coverage."
)

assert not cf_dictionary["standard_metric"].duplicated().any(), (
    "Duplicate standardized metric definitions found."
)


# 11. EXPORT CASH FLOW DATA DICTIONARY


dictionary_path = (
    metadata_dir / "cf_data_dictionary.csv"
)

cf_dictionary.to_csv(
    dictionary_path,
    index=False,
    encoding="utf-8-sig"
)


# 12. MERGE STANDARDIZED METADATA


clean_cf = clean_cf.merge(
    cf_dictionary[
        [
            "metric_original",
            "standard_metric",
            "unit",
            "metric_category",
            "comparability_status",
            "comparability_note"
        ]
    ],
    on="metric_original",
    how="left",
    validate="many_to_one"
)



# 13. ORGANIZE STANDARDIZED DATASET


standardized_cf = clean_cf[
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
        "original_value",
        "revised_value",
        "difference",
        "reason",
        "reason_detail",
        "evidence_source",
        "evidence_url"
    ]
].sort_values(
    ["year", "standard_metric"]
).reset_index(drop=True)



# 14. VALIDATE STANDARDIZED RECORDS


assert len(standardized_cf) == 78, (
    "Unexpected standardized Cash Flow record count."
)

assert standardized_cf["standard_metric"].nunique() == 13, (
    "Unexpected number of standardized Cash Flow metrics."
)

duplicate_count = standardized_cf.duplicated(
    subset=["year", "standard_metric"]
).sum()

assert duplicate_count == 0, (
    "Duplicate standardized metric-year records found."
)

required_columns = [
    "standard_metric",
    "selected_value",
    "unit",
    "metric_category",
    "verification_status"
]

assert standardized_cf[
    required_columns
].notna().all().all(), (
    "Missing essential standardized Cash Flow information."
)



# 15. VALIDATE RECONCILIATION DETAILS


# Exclude observations without a comparable reporting version
compared_rows = standardized_cf.loc[
    standardized_cf["verification_status"]
    != "SINGLE_SOURCE_AVAILABLE"
].copy()

# All compared observations must retain detailed audit records
required_audit_columns = [
    "original_value",
    "revised_value",
    "difference",
    "reason",
    "reason_detail"
]

assert compared_rows[
    required_audit_columns
].notna().all().all(), (
    "Source reconciliation details are incomplete."
)

# Verify that the selected value matches the revised source
assert (
    (
        compared_rows["selected_value"]
        - compared_rows["revised_value"]
    ).abs() < 0.000001
).all(), (
    "Selected values do not match the revised source values."
)

# Preserve unresolved reconciliation discrepancies
pending_count = (
    standardized_cf["verification_status"]
    == "PENDING_CAUSE_CONFIRMATION"
).sum()



# 16. EXPORT STANDARDIZED CASH FLOW DATASET


output_path = (
    processed_dir
    / "annual_cf_2020_2025_standardized.csv"
)

standardized_cf.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)


# 17. DISPLAY FINAL VALIDATION SUMMARY


print("\nSTANDARDIZED CASH FLOW SUMMARY:")

print(
    "Total records:",
    len(standardized_cf)
)

print(
    "Unique standardized metrics:",
    standardized_cf["standard_metric"].nunique()
)

print(
    "Missing standardized mappings:",
    standardized_cf["standard_metric"].isna().sum()
)

print(
    "Duplicate metric-year records:",
    duplicate_count
)

print(
    "Compared observations:",
    len(compared_rows)
)

print(
    "Unresolved reconciliation differences:",
    pending_count
)

print("\nRECORDS BY YEAR:")
print(
    standardized_cf.groupby("year").size()
)

print("\nVERIFICATION STATUS SUMMARY:")
print(
    standardized_cf["verification_status"].value_counts()
)

print("\nUNRESOLVED AUDIT ITEMS:")

pending_rows = standardized_cf.loc[
    standardized_cf["verification_status"]
    == "PENDING_CAUSE_CONFIRMATION",
    [
        "year",
        "standard_metric",
        "selected_value",
        "difference",
        "reason_detail"
    ]
]

if pending_rows.empty:
    print("None")
else:
    print(pending_rows.to_string(index=False))

print("\nDATA DICTIONARY EXPORTED:")
print(dictionary_path)

print("\nSTANDARDIZED CASH FLOW EXPORTED:")
print(output_path)
