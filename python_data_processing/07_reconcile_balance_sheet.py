
import runpy
from pathlib import Path

import pandas as pd


# 1. Define project directory
project_dir = Path(__file__).resolve().parent.parent

# 2. Reuse the Balance Sheet extraction results
extraction = runpy.run_path(
    str(project_dir / "src" / "06_extract_balance_sheet.py")
)

balance_sheet_all = extraction["balance_sheet_all"].copy()

# 3. Compare consecutive reporting versions
audit_records = []

for (year, metric), group in balance_sheet_all.groupby(
    ["year", "metric"]
):

    group = group.sort_values("source_year")

    if len(group) < 2:
        continue

    previous = group.iloc[-2]
    latest = group.iloc[-1]

    difference = latest["value"] - previous["value"]

    if abs(difference) <= 0.000001:
        status = "EXACT_MATCH"
    else:
        status = "REQUIRES_REVIEW"

    audit_records.append({
        "year": year,
        "metric": metric,
        "original_value": previous["value"],
        "revised_value": latest["value"],
        "difference": difference,
        "absolute_difference": abs(difference),
        "original_source": previous["source_file"],
        "revised_source": latest["source_file"],
        "verification_status": status
    })

# 4. Create the reconciliation dataset
bs_reconciliation = pd.DataFrame(audit_records)

# 5. Display reconciliation summary
print("\nBALANCE SHEET RECONCILIATION SUMMARY:")
print("Compared metric-year pairs:", len(bs_reconciliation))

print("\nVERIFICATION STATUS:")
print(
    bs_reconciliation[
        "verification_status"
    ].value_counts()
)

print("\nRESULTS BY YEAR:")
print(
    bs_reconciliation.groupby(
        ["year", "verification_status"]
    ).size().unstack(fill_value=0)
)

# 6. Review all non-matching observations
differences = bs_reconciliation.loc[
    bs_reconciliation["verification_status"]
    == "REQUIRES_REVIEW"
].copy()

print("\nDIFFERENCES BY YEAR:")
print(differences.groupby("year").size())

print("\nLARGEST DIFFERENCES:")
print(
    differences.sort_values(
        "absolute_difference",
        ascending=False
    )[
        ["year", "metric", "original_value",
         "revised_value", "difference"]
    ].head(20).to_string(index=False)
)

# 7. Export the full reconciliation audit
audit_dir = project_dir / "Data" / "audit"
audit_dir.mkdir(parents=True, exist_ok=True)

output_path = (
    audit_dir / "bs_source_reconciliation_2020_2025.csv"
)

bs_reconciliation.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nRECONCILIATION AUDIT EXPORTED:")
print(output_path)


# 8. Investigate FY 2024 reporting precision differences
from decimal import Decimal, ROUND_HALF_UP


def commercial_round(value, decimal_places):
    quantizer = Decimal("1").scaleb(-decimal_places)

    return float(
        Decimal(str(value)).quantize(
            quantizer,
            rounding=ROUND_HALF_UP
        )
    )


fy2024 = bs_reconciliation.loc[
    bs_reconciliation["year"] == 2024
].copy()

ratio_metrics = {
    "Equity ratio",
    "Net gearing",
    "Net debt/EBITDA",
    "ROCE"
}

fy2024["decimal_places"] = fy2024["metric"].apply(
    lambda metric: 3 if metric in ratio_metrics else 0
)

fy2024["revised_rounded"] = fy2024.apply(
    lambda row: commercial_round(
        row["revised_value"],
        int(row["decimal_places"])
    ),
    axis=1
)

fy2024["rounding_match"] = (
    (
        fy2024["original_value"]
        - fy2024["revised_rounded"]
    ).abs() < 0.000001
)

print("\nFY 2024 ROUNDING INVESTIGATION:")
print("Total metrics:", len(fy2024))
print("Rounding matches:", fy2024["rounding_match"].sum())
print("Rounding exceptions:", (~fy2024["rounding_match"]).sum())

print("\nFY 2024 ROUNDING EXCEPTIONS:")
exceptions = fy2024.loc[
    ~fy2024["rounding_match"],
    [
        "metric",
        "original_value",
        "revised_value",
        "revised_rounded",
        "difference"
    ]
]

if exceptions.empty:
    print("None")
else:
    print(exceptions.to_string(index=False))

# 9. Update FY 2024 reconciliation classifications
rounding_metrics = set(
    fy2024.loc[fy2024["rounding_match"], "metric"]
)

rounding_mask = (
    (bs_reconciliation["year"] == 2024)
    & bs_reconciliation["metric"].isin(rounding_metrics)
)

bs_reconciliation.loc[
    rounding_mask, "verification_status"
] = "ROUNDING_COMPATIBLE"

# 10. Export updated reconciliation audit
bs_reconciliation.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nUPDATED RECONCILIATION STATUS:")
print(bs_reconciliation["verification_status"].value_counts())


# 11. Correct the FY 2024 Net debt/EBITDA precision
net_debt_mask = (
    (bs_reconciliation["year"] == 2024)
    & (bs_reconciliation["metric"] == "Net debt/EBITDA")
)

net_debt_record = bs_reconciliation.loc[net_debt_mask]

assert len(net_debt_record) == 1, (
    "Expected one FY 2024 Net debt/EBITDA record."
)

original_value = net_debt_record["original_value"].iloc[0]
revised_value = net_debt_record["revised_value"].iloc[0]

assert abs(
    commercial_round(revised_value, 1) - original_value
) < 0.000001, (
    "Net debt/EBITDA does not match at one decimal place."
)

bs_reconciliation.loc[
    net_debt_mask, "verification_status"
] = "ROUNDING_COMPATIBLE"

# 12. Review remaining FY 2024 differences
remaining_2024 = bs_reconciliation.loc[
    (bs_reconciliation["year"] == 2024)
    & (bs_reconciliation["verification_status"] == "REQUIRES_REVIEW")
]

print("\nFY 2024 REMAINING DIFFERENCES:")
print(
    remaining_2024[
        ["metric", "original_value", "revised_value", "difference"]
    ].to_string(index=False)
)

# 13. Review all FY 2023 differences
remaining_2023 = bs_reconciliation.loc[
    (bs_reconciliation["year"] == 2023)
    & (bs_reconciliation["verification_status"] == "REQUIRES_REVIEW")
]

print("\nFY 2023 DIFFERENCES:")
print(
    remaining_2023[
        ["metric", "original_value", "revised_value", "difference"]
    ].to_string(index=False)
)

# 14. Save updated reconciliation results
bs_reconciliation.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nFINAL RECONCILIATION STATUS:")
print(bs_reconciliation["verification_status"].value_counts())


# 15. Document verified FY 2023 purchase price adjustments
verified_2023_adjustments = {
    "Intangible assets": -44.0,
    "PPE": 60.0,
    "Retained earnings": -2.0,
    "Deferred tax liabilities": 18.0
}

evidence_url_2023 = (
    "https://reporting-hub.group.dhl.com/2024-fy/en/"
    "consolidated-financial-statements/"
    "notes-to-the-consolidated-financial-statements-of-deutsche-post-ag/"
    "basis-of-preparation/"
)

# 16. Initialize audit documentation columns
bs_reconciliation["reason"] = "NOT_YET_CLASSIFIED"
bs_reconciliation["evidence_source"] = ""
bs_reconciliation["evidence_url"] = ""

# 17. Verify direct PPA adjustments against official disclosures
for metric, expected_difference in verified_2023_adjustments.items():

    mask = (
        (bs_reconciliation["year"] == 2023)
        & (bs_reconciliation["metric"] == metric)
    )

    assert mask.sum() == 1, (
        f"Expected exactly one FY 2023 record for {metric}"
    )

    actual_difference = bs_reconciliation.loc[
        mask, "difference"
    ].iloc[0]

    assert abs(actual_difference - expected_difference) < 0.001, (
        f"Unexpected adjustment for {metric}"
    )

    bs_reconciliation.loc[
        mask, "verification_status"
    ] = "VERIFIED_OFFICIAL_NOTE"

    bs_reconciliation.loc[
        mask, "reason"
    ] = "PPA_MNG_KARGO_DHL_LOGISTICS"

    bs_reconciliation.loc[
        mask, "evidence_source"
    ] = "DHL Group Annual Report 2024, Note 4"

    bs_reconciliation.loc[
        mask, "evidence_url"
    ] = evidence_url_2023

# 18. Flag FY 2023 aggregate and ratio changes
derived_2023_metrics = [
    "Equity",
    "Equity attributable to DPAG shareholders",
    "Equity ratio",
    "Non-current provisions and liabilities",
    "Noncurrent assets",
    "Total assets",
    "Total equity and liabilities"
]

derived_mask = (
    (bs_reconciliation["year"] == 2023)
    & bs_reconciliation["metric"].isin(derived_2023_metrics)
)

bs_reconciliation.loc[
    derived_mask, "verification_status"
] = "REQUIRES_FORMULA_VALIDATION"

bs_reconciliation.loc[
    derived_mask, "reason"
] = "DERIVED_PPA_ADJUSTMENT"

bs_reconciliation.loc[
    derived_mask, "evidence_source"
] = "DHL Group Annual Report 2024, Note 4"

bs_reconciliation.loc[
    derived_mask, "evidence_url"
] = evidence_url_2023

# 19. Preserve unresolved FY 2024 differences
pending_2024_mask = (
    (bs_reconciliation["year"] == 2024)
    & (bs_reconciliation["verification_status"] == "REQUIRES_REVIEW")
)

bs_reconciliation.loc[
    pending_2024_mask, "verification_status"
] = "PENDING_CAUSE_CONFIRMATION"

bs_reconciliation.loc[
    pending_2024_mask, "reason"
] = "NOT_EXPLAINED_BY_STANDARD_ROUNDING"

# 20. Preserve FY 2022 adjustment audit references
fy2022_mask = (
    (bs_reconciliation["year"] == 2022)
    & (bs_reconciliation["verification_status"] == "REQUIRES_REVIEW")
)

bs_reconciliation.loc[
    fy2022_mask, "reason"
] = "SEE_BS_FY2022_ADJUSTMENT_AUDIT"

# 21. Export updated reconciliation audit
bs_reconciliation.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nDOCUMENTED BALANCE SHEET RECONCILIATION:")
print(
    bs_reconciliation["verification_status"].value_counts()
)

print("\nREMAINING FY 2023 FORMULA CHECKS:")
print(
    bs_reconciliation.loc[
        derived_mask,
        ["metric", "difference", "verification_status"]
    ].to_string(index=False)
)

print("\nDOCUMENTED AUDIT EXPORTED:")
print(output_path)


# 22. Validate FY 2023 aggregate adjustments
fy2023 = bs_reconciliation.loc[
    bs_reconciliation["year"] == 2023
].set_index("metric")


def get_difference(metric):
    return float(fy2023.loc[metric, "difference"])


# 23. Define aggregate reconciliation formulas
aggregate_checks = {
    "Noncurrent assets": (
        get_difference("PPE")
        + get_difference("Intangible assets")
    ),
    "Non-current provisions and liabilities": (
        get_difference("Deferred tax liabilities")
    ),
    "Equity attributable to DPAG shareholders": (
        get_difference("Retained earnings")
    ),
    "Equity": (
        get_difference(
            "Equity attributable to DPAG shareholders"
        )
        + get_difference("Non controlling interests")
    ),
    "Total assets": (
        get_difference("Noncurrent assets")
        + get_difference("Current assets")
    ),
    "Total equity and liabilities": (
        get_difference("Equity")
        + get_difference(
            "Non-current provisions and liabilities"
        )
        + get_difference(
            "Current provisions and liabilities"
        )
    )
}

# 24. Compare expected and reported changes
validation_records = []

for metric, expected_change in aggregate_checks.items():

    actual_change = get_difference(metric)

    passed = abs(
        actual_change - expected_change
    ) < 0.001

    validation_records.append({
        "metric": metric,
        "expected_change": expected_change,
        "actual_change": actual_change,
        "validation_passed": passed
    })


# 25. Validate the equity ratio
original_equity = float(
    fy2023.loc["Equity", "original_value"]
)
original_assets = float(
    fy2023.loc["Total assets", "original_value"]
)

revised_equity = float(
    fy2023.loc["Equity", "revised_value"]
)
revised_assets = float(
    fy2023.loc["Total assets", "revised_value"]
)

original_ratio_calculated = commercial_round(
    original_equity / original_assets, 3
)

revised_ratio_calculated = commercial_round(
    revised_equity / revised_assets, 3
)

original_ratio_reported = float(
    fy2023.loc["Equity ratio", "original_value"]
)

revised_ratio_reported = float(
    fy2023.loc["Equity ratio", "revised_value"]
)

ratio_passed = (
    abs(
        original_ratio_calculated
        - original_ratio_reported
    ) < 0.000001
    and abs(
        revised_ratio_calculated
        - revised_ratio_reported
    ) < 0.000001
)

validation_records.append({
    "metric": "Equity ratio",
    "expected_change": (
        revised_ratio_calculated
        - original_ratio_calculated
    ),
    "actual_change": get_difference("Equity ratio"),
    "validation_passed": ratio_passed
})

# 26. Create the validation results
formula_validation = pd.DataFrame(validation_records)

print("\nFY 2023 AGGREGATE FORMULA VALIDATION:")
print(formula_validation.to_string(index=False))

print("\nFORMULA VALIDATION SUMMARY:")
print(
    formula_validation["validation_passed"].value_counts()
)

# 27. Update verified formula statuses
validated_metrics = set(
    formula_validation.loc[
        formula_validation["validation_passed"],
        "metric"
    ]
)

validated_mask = (
    (bs_reconciliation["year"] == 2023)
    & bs_reconciliation["metric"].isin(validated_metrics)
    & (
        bs_reconciliation["verification_status"]
        == "REQUIRES_FORMULA_VALIDATION"
    )
)

bs_reconciliation.loc[
    validated_mask, "verification_status"
] = "FORMULA_VALIDATED"

bs_reconciliation.loc[
    validated_mask, "reason"
] = "AGGREGATE_CHANGE_RECONCILED"

# 28. Export updated audit
bs_reconciliation.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nUPDATED RECONCILIATION STATUS:")
print(
    bs_reconciliation["verification_status"].value_counts()
)


# 29. Load the existing FY 2022 adjustment audit
fy2022_audit_path = (
    project_dir
    / "Data"
    / "audit"
    / "bs_fy2022_adjustment_audit.csv"
)

fy2022_audit = pd.read_csv(fy2022_audit_path)

# 30. Prepare FY 2022 audit fields for merging
fy2022_audit["year"] = 2022

fy2022_audit = fy2022_audit[
    [
        "year",
        "metric",
        "reason",
        "verification_status",
        "evidence_source",
        "evidence_url"
    ]
].copy()

# Only merge comparable metric-year records
fy2022_audit = fy2022_audit.drop_duplicates(
    subset=["year", "metric"]
)

# 31. Join FY 2022 documentation
bs_reconciliation = bs_reconciliation.merge(
    fy2022_audit,
    on=["year", "metric"],
    how="left",
    suffixes=("", "_fy2022"),
    validate="one_to_one"
)

# 32. Update FY 2022 status and documentation
fy2022_match = (
    (bs_reconciliation["year"] == 2022)
    & bs_reconciliation["verification_status_fy2022"].notna()
)

for column in [
    "reason",
    "verification_status",
    "evidence_source",
    "evidence_url"
]:
    bs_reconciliation.loc[
        fy2022_match, column
    ] = bs_reconciliation.loc[
        fy2022_match, f"{column}_fy2022"
    ]

# 33. Remove temporary columns
bs_reconciliation = bs_reconciliation.drop(
    columns=[
        "reason_fy2022",
        "verification_status_fy2022",
        "evidence_source_fy2022",
        "evidence_url_fy2022"
    ]
)

# 34. Export the consolidated audit
bs_reconciliation.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nCONSOLIDATED BALANCE SHEET AUDIT:")
print(bs_reconciliation["verification_status"].value_counts())

print("\nFY 2022 RECORDS UPDATED:")
print(fy2022_match.sum())

print("\nFINAL AUDIT EXPORTED:")
print(output_path)


# 35. Validate FY 2022 aggregate adjustments
fy2022 = bs_reconciliation.loc[
    bs_reconciliation["year"] == 2022
].set_index("metric")


def get_2022_change(metric):
    return float(fy2022.loc[metric, "difference"])


# Expected changes based on the reported component adjustments
expected_2022_changes = {
    "Current assets": 456 - 283,
    "Noncurrent assets": 25,
    "Equity": 15,
    "Current provisions and liabilities": 501 - 659,
    "Non-current provisions and liabilities": 331 + 10,
    "Total assets": 173 + 25,
    "Total equity and liabilities": 15 + 341 - 158,
    "Capital employed (total assets - current liabilities)": (
        198 - (-158)
    )
}

validation_records = []

for metric, expected in expected_2022_changes.items():
    actual = get_2022_change(metric)

    validation_records.append({
        "metric": metric,
        "expected_change": expected,
        "actual_change": actual,
        "validation_passed": abs(actual - expected) < 0.001
    })

# 36. Validate the FY 2022 equity ratio
original_ratio = commercial_round(
    fy2022.loc["Equity", "original_value"]
    / fy2022.loc["Total assets", "original_value"],
    3
)

revised_ratio = commercial_round(
    fy2022.loc["Equity", "revised_value"]
    / fy2022.loc["Total assets", "revised_value"],
    3
)

reported_original_ratio = float(
    fy2022.loc["Equity ratio", "original_value"]
)

reported_revised_ratio = float(
    fy2022.loc["Equity ratio", "revised_value"]
)

ratio_passed = (
    abs(original_ratio - reported_original_ratio) < 0.000001
    and abs(revised_ratio - reported_revised_ratio) < 0.000001
)

validation_records.append({
    "metric": "Equity ratio",
    "expected_change": revised_ratio - original_ratio,
    "actual_change": get_2022_change("Equity ratio"),
    "validation_passed": ratio_passed
})

# 37. Review formula validation results
validation_2022 = pd.DataFrame(validation_records)

print("\nFY 2022 FORMULA VALIDATION:")
print(validation_2022.to_string(index=False))

# 38. Update successfully validated records
validated_2022_metrics = set(
    validation_2022.loc[
        validation_2022["validation_passed"],
        "metric"
    ]
)

mask_2022_validated = (
    (bs_reconciliation["year"] == 2022)
    & bs_reconciliation["metric"].isin(validated_2022_metrics)
    & (
        bs_reconciliation["verification_status"]
        == "REQUIRES_FORMULA_VALIDATION"
    )
)

bs_reconciliation.loc[
    mask_2022_validated, "verification_status"
] = "FORMULA_VALIDATED"

# 39. Preserve the unresolved ROCE definition
roce_mask = (
    (bs_reconciliation["year"] == 2022)
    & (bs_reconciliation["metric"] == "ROCE")
)

bs_reconciliation.loc[
    roce_mask, "verification_status"
] = "REQUIRES_FORMULA_VALIDATION"

# 40. Define detailed explanations for FY 2022 adjustments
fy2022_details = {
    "Intangible assets": (
        "Increase of EUR 25 million associated with the "
        "finalization of purchase price allocation for Monta Group."
    ),
    "Non controlling interests": (
        "Increase of EUR 15 million associated with the "
        "Monta Group purchase price allocation adjustment."
    ),
    "Deferred tax liabilities": (
        "Increase of EUR 10 million associated with the "
        "Monta Group purchase price allocation adjustment."
    ),
    "Current financial assets": (
        "EUR 444 million reclassified from Other current assets "
        "to Current financial assets."
    ),
    "Other current assets": (
        "Decrease of EUR 444 million corresponding to the "
        "reclassification into Current financial assets."
    ),
    "Current financial liabilities": (
        "EUR 324 million reclassified from Other current "
        "liabilities to Current financial liabilities."
    ),
    "Other current liabilities": (
        "Decrease of EUR 324 million corresponding to the "
        "reclassification into Current financial liabilities."
    ),
    "Non-current financial liabilities": (
        "EUR 24 million reclassified from Other non-current "
        "liabilities to Non-current financial liabilities."
    ),
    "Other non-current liabilities": (
        "Decrease of EUR 24 million corresponding to the "
        "reclassification into Non-current financial liabilities."
    ),
    "Current assets": (
        "Increase of EUR 173 million, corresponding to the "
        "difference between revised current income tax assets "
        "of EUR 456 million and previously reported income "
        "tax assets of EUR 283 million."
    ),
    "Noncurrent assets": (
        "Increase of EUR 25 million, corresponding to the "
        "adjustment in Intangible assets."
    ),
    "Equity": (
        "Increase of EUR 15 million, corresponding to the "
        "adjustment in Non controlling interests."
    ),
    "Current provisions and liabilities": (
        "Decrease of EUR 158 million, corresponding to the "
        "difference between revised current income tax "
        "liabilities of EUR 501 million and previously "
        "reported income tax liabilities of EUR 659 million."
    ),
    "Non-current provisions and liabilities": (
        "Increase of EUR 341 million, comprising EUR 331 "
        "million in non-current income tax liabilities and "
        "EUR 10 million in deferred tax liabilities."
    ),
    "Total assets": (
        "Increase of EUR 198 million, comprising EUR 173 "
        "million in Current assets and EUR 25 million "
        "in Noncurrent assets."
    ),
    "Total equity and liabilities": (
        "Increase of EUR 198 million, comprising EUR 15 "
        "million in Equity, EUR 341 million in non-current "
        "liabilities, and a decrease of EUR 158 million "
        "in current liabilities."
    ),
    "Capital employed (total assets - current liabilities)": (
        "Increase of EUR 356 million, calculated from the "
        "EUR 198 million increase in Total assets and the "
        "EUR 158 million decrease in current liabilities."
    ),
    "Equity ratio": (
        "The reported change is consistent with the "
        "recalculated Equity-to-Total-assets ratio "
        "at three decimal places."
    ),
    "ROCE": (
        "Reported ROCE changed from 0.179 to 0.178. "
        "The underlying calculation basis requires "
        "additional validation."
    )
}

# 41. Define detailed explanations for FY 2023 adjustments
fy2023_details = {
    "Intangible assets": (
        "Decrease of EUR 44 million associated with "
        "purchase price allocation adjustments."
    ),
    "PPE": (
        "Increase of EUR 60 million associated with "
        "purchase price allocation adjustments."
    ),
    "Deferred tax liabilities": (
        "Increase of EUR 18 million associated with "
        "purchase price allocation adjustments."
    ),
    "Retained earnings": (
        "Decrease of EUR 2 million associated with "
        "purchase price allocation adjustments."
    )
}

# 42. Create descriptive audit notes
def build_reason_detail(row):
    year = int(row["year"])
    metric = row["metric"]
    status = row["verification_status"]

    if year == 2022 and metric in fy2022_details:
        return fy2022_details[metric]

    if year == 2023 and metric in fy2023_details:
        return fy2023_details[metric]

    if status == "FORMULA_VALIDATED":
        return (
            "The reported aggregate change is consistent "
            "with changes in its underlying components."
        )

    if status == "ROUNDING_COMPATIBLE":
        return (
            "The revised value is consistent with the "
            "original value when rounded to the original "
            "reporting precision."
        )

    if status == "EXACT_MATCH":
        return (
            "No numerical difference between the "
            "two reporting versions."
        )

    if status == "PENDING_CAUSE_CONFIRMATION":
        return (
            "The revised value does not match the original "
            "value under the tested rounding convention. "
            "The cause has not yet been confirmed."
        )

    return (
        "The reported difference requires further "
        "accounting review."
    )


bs_reconciliation["reason_detail"] = (
    bs_reconciliation.apply(
        build_reason_detail,
        axis=1
    )
)

# 43. Update classification for validated FY 2022 formulas
bs_reconciliation.loc[
    mask_2022_validated, "reason"
] = "AGGREGATE_CHANGE_RECONCILED"

# 44. Keep the outstanding ROCE review explicit
bs_reconciliation.loc[
    roce_mask, "reason"
] = "ROCE_CALCULATION_REQUIRES_VALIDATION"

# 45. Export the documented reconciliation audit
bs_reconciliation.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nFY 2022 FORMULA VALIDATION SUMMARY:")
print(validation_2022["validation_passed"].value_counts())

print("\nFINAL DOCUMENTED AUDIT STATUS:")
print(bs_reconciliation["verification_status"].value_counts())

print("\nRECORDS STILL REQUIRING VALIDATION:")
pending_statuses = [
    "REQUIRES_FORMULA_VALIDATION",
    "PENDING_CAUSE_CONFIRMATION",
    "REQUIRES_REVIEW"
]

print(
    bs_reconciliation.loc[
        bs_reconciliation["verification_status"].isin(
            pending_statuses
        ),
        ["year", "metric", "verification_status", "reason_detail"]
    ].to_string(index=False)
)

print("\nDOCUMENTED AUDIT EXPORTED:")
print(output_path)


# 46. Validate FY 2022 ROCE using source-reported EBIT
roce_source_data = balance_sheet_all.loc[
    (balance_sheet_all["year"] == 2022)
    & balance_sheet_all["metric"].isin([
        "EBIT",
        "Capital employed (total assets - current liabilities)",
        "ROCE"
    ])
].copy()

roce_comparison = roce_source_data.pivot(
    index="source_year",
    columns="metric",
    values="value"
)

# 47. Recalculate ROCE for each reporting version
roce_comparison["calculated_roce"] = (
    roce_comparison["EBIT"]
    / roce_comparison[
        "Capital employed (total assets - current liabilities)"
    ]
)

roce_comparison["calculated_roce_rounded"] = (
    roce_comparison["calculated_roce"]
    .apply(lambda value: commercial_round(value, 3))
)

roce_comparison["validation_passed"] = (
    (
        roce_comparison["calculated_roce_rounded"]
        - roce_comparison["ROCE"]
    ).abs() < 0.000001
)

print("\nFY 2022 ROCE VALIDATION:")
print(
    roce_comparison[
        ["EBIT", "ROCE", "calculated_roce",
         "calculated_roce_rounded", "validation_passed"]
    ].to_string()
)

# 48. Update ROCE audit only when both versions match
if (
    set(roce_comparison.index) == {2022, 2023}
    and roce_comparison["validation_passed"].all()
):

    bs_reconciliation.loc[
        roce_mask, "verification_status"
    ] = "FORMULA_VALIDATED"

    bs_reconciliation.loc[
        roce_mask, "reason"
    ] = "ROCE_CHANGE_RECONCILED"

    bs_reconciliation.loc[
        roce_mask, "reason_detail"
    ] = (
        "FY 2022 EBIT remained unchanged at EUR 8,436 million, "
        "while reported capital employed increased from "
        "EUR 47,015 million to EUR 47,371 million. "
        "The resulting ROCE decreased from 17.9% to 17.8%, "
        "consistent with EBIT divided by reported capital employed."
    )

# 49. Save the final documented reconciliation
bs_reconciliation.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nFINAL AUDIT STATUS:")
print(bs_reconciliation["verification_status"].value_counts())
