
import runpy
from pathlib import Path

import pandas as pd


# 1. Define project directory
project_dir = Path(__file__).resolve().parent.parent

# 2. Load extracted Cash Flow data
processing_dir = Path(__file__).resolve().parent

extraction = runpy.run_path(
    str(processing_dir / "11_extract_cash_flow.py")
)

cash_flow_all = extraction["cash_flow_all"].copy()
# 3. Investigate FY 2020 source coverage
fy2020_coverage = (
    cash_flow_all.loc[cash_flow_all["year"] == 2020]
    .groupby(["metric", "source_year"])
    .size()
    .unstack(fill_value=0)
)

print("\nFY 2020 CASH FLOW SOURCE COVERAGE:")
print(fy2020_coverage.to_string())

# 4. Compare available reporting versions
audit_records = []

for (year, metric), group in cash_flow_all.groupby(
    ["year", "metric"]
):

    group = group.sort_values("source_year")

    if len(group) < 2:
        continue

    original = group.iloc[-2]
    revised = group.iloc[-1]

    difference = (
        revised["value"] - original["value"]
    )

    status = (
        "EXACT_MATCH"
        if abs(difference) <= 0.000001
        else "REQUIRES_REVIEW"
    )

    audit_records.append({
        "year": year,
        "metric": metric,
        "original_value": original["value"],
        "revised_value": revised["value"],
        "difference": difference,
        "absolute_difference": abs(difference),
        "original_source": original["source_file"],
        "revised_source": revised["source_file"],
        "verification_status": status
    })

# 5. Build the reconciliation audit
cf_reconciliation = pd.DataFrame(audit_records)

assert not cf_reconciliation.duplicated(
    subset=["year", "metric"]
).any(), "Duplicate reconciliation records detected."

# 6. Display reconciliation results
print("\nCASH FLOW RECONCILIATION SUMMARY:")
print("Compared metric-year pairs:", len(cf_reconciliation))

print("\nVERIFICATION STATUS:")
print(
    cf_reconciliation[
        "verification_status"
    ].value_counts()
)

print("\nRESULTS BY YEAR:")
print(
    cf_reconciliation.groupby(
        ["year", "verification_status"]
    ).size().unstack(fill_value=0)
)

# 7. Investigate differences
differences = cf_reconciliation.loc[
    cf_reconciliation["verification_status"]
    == "REQUIRES_REVIEW"
].copy()

print("\nDIFFERENCES BY YEAR:")
print(differences.groupby("year").size())

print("\nLARGEST DIFFERENCES:")
if differences.empty:
    print("None")
else:
    print(
        differences.sort_values(
            "absolute_difference",
            ascending=False
        )[
            [
                "year",
                "metric",
                "original_value",
                "revised_value",
                "difference"
            ]
        ].head(25).to_string(index=False)
    )

# 8. Initialize documentation columns
cf_reconciliation["reason"] = "NOT_YET_CLASSIFIED"
cf_reconciliation["reason_detail"] = (
    "The difference has not yet been investigated."
)
cf_reconciliation["evidence_source"] = ""
cf_reconciliation["evidence_url"] = ""

# 9. Export reconciliation audit
audit_dir = project_dir / "Data" / "audit"
audit_dir.mkdir(parents=True, exist_ok=True)

output_path = (
    audit_dir / "cf_source_reconciliation_2020_2025.csv"
)

cf_reconciliation.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nCASH FLOW RECONCILIATION AUDIT EXPORTED:")
print(output_path)


from decimal import Decimal, ROUND_HALF_UP


# 10. Define official documentation for FY 2023 adjustments
evidence_url_2023 = (
    "https://reporting-hub.group.dhl.com/2024-fy/en/"
    "consolidated-financial-statements/"
    "notes-to-the-consolidated-financial-statements-of-deutsche-post-ag/"
    "basis-of-preparation/"
)

verified_2023 = {
    "Depreciation/amortization": {
        "difference": 2.0,
        "detail": (
            "FY 2023 depreciation and amortization increased "
            "by EUR 2 million due to retrospective adjustments "
            "following the final purchase price allocations "
            "for MNG Kargo and DHL Logistics."
        )
    },
    "EBIT": {
        "difference": -2.0,
        "detail": (
            "FY 2023 EBIT decreased by EUR 2 million, "
            "consistent with the additional depreciation "
            "recognized following purchase price allocation "
            "adjustments."
        )
    }
}

# 11. Classify exact matches
exact_mask = (
    cf_reconciliation["verification_status"] == "EXACT_MATCH"
)

cf_reconciliation.loc[
    exact_mask, "reason"
] = "NO_NUMERICAL_DIFFERENCE"

cf_reconciliation.loc[
    exact_mask, "reason_detail"
] = "The two reporting versions contain the same value."

# 12. Validate official FY 2023 adjustments
for metric, information in verified_2023.items():

    mask = (
        (cf_reconciliation["year"] == 2023)
        & (cf_reconciliation["metric"] == metric)
    )

    assert mask.sum() == 1, (
        f"Expected one FY 2023 record for {metric}"
    )

    actual_difference = cf_reconciliation.loc[
        mask, "difference"
    ].iloc[0]

    assert abs(
        actual_difference - information["difference"]
    ) < 0.000001, (
        f"Unexpected FY 2023 adjustment: {metric}"
    )

    cf_reconciliation.loc[
        mask, "verification_status"
    ] = "VERIFIED_OFFICIAL_NOTE"

    cf_reconciliation.loc[
        mask, "reason"
    ] = "PPA_PRIOR_YEAR_ADJUSTMENT"

    cf_reconciliation.loc[
        mask, "reason_detail"
    ] = information["detail"]

    cf_reconciliation.loc[
        mask, "evidence_source"
    ] = "DHL Group Annual Report 2024, Note 4"

    cf_reconciliation.loc[
        mask, "evidence_url"
    ] = evidence_url_2023


# 13. Define commercial rounding
def commercial_round(value):
    return float(
        Decimal(str(value)).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP
        )
    )


# 14. Investigate FY 2024 reporting precision
fy2024 = cf_reconciliation.loc[
    cf_reconciliation["year"] == 2024
].copy()

fy2024["revised_rounded"] = (
    fy2024["revised_value"].apply(commercial_round)
)

fy2024["rounding_match"] = (
    (
        fy2024["revised_rounded"]
        - fy2024["original_value"]
    ).abs() < 0.000001
)

print("\nFY 2024 ROUNDING INVESTIGATION:")
print("Total metrics:", len(fy2024))
print("Rounding matches:", int(fy2024["rounding_match"].sum()))
print("Rounding exceptions:", int((~fy2024["rounding_match"]).sum()))

print("\nFY 2024 ROUNDING EXCEPTIONS:")
print(
    fy2024.loc[
        ~fy2024["rounding_match"],
        [
            "metric",
            "original_value",
            "revised_value",
            "revised_rounded",
            "difference"
        ]
    ].to_string(index=False)
)

# 15. Classify rounding-compatible observations
rounding_metrics = set(
    fy2024.loc[fy2024["rounding_match"], "metric"]
)

rounding_mask = (
    (cf_reconciliation["year"] == 2024)
    & cf_reconciliation["metric"].isin(rounding_metrics)
)

cf_reconciliation.loc[
    rounding_mask, "verification_status"
] = "ROUNDING_COMPATIBLE"

cf_reconciliation.loc[
    rounding_mask, "reason"
] = "REPORTING_PRECISION_DIFFERENCE"

cf_reconciliation.loc[
    rounding_mask, "reason_detail"
] = (
    "The revised FY 2024 value is consistent with the "
    "original value when rounded to whole EUR millions. "
    "This confirms numerical compatibility but does not "
    "independently establish the accounting cause."
)

cf_reconciliation.loc[
    rounding_mask, "evidence_source"
] = "DHL Group Statbooks FY 2024 and FY 2025"

# 16. Preserve unresolved FY 2024 exceptions
pending_mask = (
    (cf_reconciliation["year"] == 2024)
    & (
        cf_reconciliation["verification_status"]
        == "REQUIRES_REVIEW"
    )
)

cf_reconciliation.loc[
    pending_mask, "verification_status"
] = "PENDING_CAUSE_CONFIRMATION"

cf_reconciliation.loc[
    pending_mask, "reason"
] = "NOT_EXPLAINED_BY_STANDARD_ROUNDING"

cf_reconciliation.loc[
    pending_mask, "reason_detail"
] = (
    "The revised value does not reproduce the originally "
    "reported value under the tested whole-million "
    "rounding convention. Further source review is required."
)

cf_reconciliation.loc[
    pending_mask, "evidence_source"
] = "DHL Group Statbooks FY 2024 and FY 2025"

# 17. Validate classification completeness
assert not (
    cf_reconciliation["verification_status"] == "REQUIRES_REVIEW"
).any(), "Unclassified reconciliation differences remain."

assert len(cf_reconciliation) == 56, (
    "Unexpected number of reconciliation records."
)

# 18. Export the updated documented audit
cf_reconciliation.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nDOCUMENTED CASH FLOW AUDIT STATUS:")
print(cf_reconciliation["verification_status"].value_counts())

print("\nREMAINING UNRESOLVED DIFFERENCES:")
print(
    cf_reconciliation.loc[
        cf_reconciliation["verification_status"]
        == "PENDING_CAUSE_CONFIRMATION",
        [
            "year",
            "metric",
            "original_value",
            "revised_value",
            "difference",
            "reason_detail"
        ]
    ].to_string(index=False)
)

print("\nDOCUMENTED CASH FLOW AUDIT EXPORTED:")
print(output_path)


# 19. Validate FY 2024 cash flow formulas in both sources
required_metrics = [
    "Operating cash flow before changes in WC",
    "Changes in Working Capital",
    "Operating cash flow after changes in WC",
    "Net capex 1)",
    "Net Cash for Leases 2)",
    "Net M&A 3)",
    "Net interest 4)",
    "Free Cash Flow"
]

fy2024_sources = cash_flow_all.loc[
    cash_flow_all["year"] == 2024
].pivot(
    index="source_year",
    columns="metric",
    values="value"
)

assert set(required_metrics).issubset(fy2024_sources.columns), (
    "Required cash flow metrics are missing."
)

assert set(fy2024_sources.index) == {2024, 2025}, (
    "Expected FY 2024 data from two reporting versions."
)

# 20. Recalculate operating cash flow
fy2024_sources["calculated_ocf_after_wc"] = (
    fy2024_sources["Operating cash flow before changes in WC"]
    + fy2024_sources["Changes in Working Capital"]
)

fy2024_sources["ocf_difference"] = (
    fy2024_sources["calculated_ocf_after_wc"]
    - fy2024_sources["Operating cash flow after changes in WC"]
)

# 21. Recalculate DHL's reported Free Cash Flow
fy2024_sources["calculated_fcf"] = (
    fy2024_sources["Operating cash flow after changes in WC"]
    + fy2024_sources["Net capex 1)"]
    + fy2024_sources["Net Cash for Leases 2)"]
    + fy2024_sources["Net M&A 3)"]
    + fy2024_sources["Net interest 4)"]
)

fy2024_sources["fcf_difference"] = (
    fy2024_sources["calculated_fcf"]
    - fy2024_sources["Free Cash Flow"]
)

# 22. Validate internal consistency
formula_tolerance = 0.01  # EUR million

fy2024_sources["formula_passed"] = (
    fy2024_sources["ocf_difference"].abs().le(formula_tolerance)
    & fy2024_sources["fcf_difference"].abs().le(formula_tolerance)
)

print("\nFY 2024 CASH FLOW FORMULA VALIDATION:")
print(
    fy2024_sources[
        [
            "calculated_ocf_after_wc",
            "ocf_difference",
            "calculated_fcf",
            "fcf_difference",
            "formula_passed"
        ]
    ].to_string()
)

# 23. Document all FY 2024 rounding-compatible differences
rounding_mask = (
    (cf_reconciliation["year"] == 2024)
    & (
        cf_reconciliation["verification_status"]
        == "ROUNDING_COMPATIBLE"
    )
)

for index, row in cf_reconciliation.loc[rounding_mask].iterrows():
    cf_reconciliation.at[index, "reason_detail"] = (
        f"FY 2024 {row['metric']} changed from "
        f"{row['original_value']:.6f} to "
        f"{row['revised_value']:.6f} EUR million, "
        f"a difference of {row['difference']:+.6f} "
        "EUR million. The revised amount reproduces "
        "the original figure when commercially rounded "
        "to whole EUR millions. The discrepancy is "
        "numerically compatible with reporting precision; "
        "this check does not independently prove that "
        "rounding was the only underlying cause."
    )

# 24. Document the two outstanding exceptions
exception_metrics = {
    "Net M&A 3)",
    "Net interest 4)"
}

exception_mask = (
    (cf_reconciliation["year"] == 2024)
    & cf_reconciliation["metric"].isin(exception_metrics)
)

assert exception_mask.sum() == 2, (
    "Expected two FY 2024 rounding exceptions."
)

both_formulas_pass = bool(
    fy2024_sources["formula_passed"].all()
)

for index, row in cf_reconciliation.loc[exception_mask].iterrows():

    formula_note = (
        "Both source versions satisfy the tested Free "
        "Cash Flow identity within EUR 0.01 million. "
        "This supports internal arithmetic consistency "
        "but does not establish the cause of the change."
        if both_formulas_pass
        else
        "At least one source version did not satisfy "
        "the tested Free Cash Flow identity."
    )

    cf_reconciliation.at[index, "reason_detail"] = (
        f"FY 2024 {row['metric']} changed from "
        f"{row['original_value']:.6f} to "
        f"{row['revised_value']:.6f} EUR million, "
        f"a difference of {row['difference']:+.6f} "
        "EUR million. Rounding the revised figure "
        "to whole EUR millions does not reproduce "
        "the originally reported figure. "
        + formula_note
        + " The accounting cause remains unconfirmed."
    )

# 25. Attach relevant source context
source_note = (
    "DHL Statbooks FY 2024 and FY 2025; "
    "DHL Group Annual Report 2025, Basis of preparation"
)

source_url = (
    "https://reporting-hub.group.dhl.com/2025-fy/en/"
    "consolidated-financial-statements/"
    "notes-to-the-consolidated-financial-statements-of-deutsche-post-ag/"
    "basis-of-preparation/"
)

fy2024_mask = cf_reconciliation["year"] == 2024

cf_reconciliation.loc[
    fy2024_mask, "evidence_source"
] = source_note

cf_reconciliation.loc[
    fy2024_mask, "evidence_url"
] = source_url

# 26. Export updated Cash Flow reconciliation
cf_reconciliation.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nFY 2024 EXCEPTION ASSESSMENT:")
print(
    cf_reconciliation.loc[
        exception_mask,
        [
            "metric",
            "difference",
            "verification_status",
            "reason_detail"
        ]
    ].to_string(index=False)
)

print("\nFINAL CASH FLOW AUDIT STATUS:")
print(cf_reconciliation["verification_status"].value_counts())

print("\nDETAILED AUDIT EXPORTED:")
print(output_path)
