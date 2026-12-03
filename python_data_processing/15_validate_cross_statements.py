
from pathlib import Path

import pandas as pd


# 1. Define project directories
project_dir = Path(__file__).resolve().parent.parent
processed_dir = project_dir / "Data" / "processed"
audit_dir = project_dir / "Data" / "audit"

audit_dir.mkdir(parents=True, exist_ok=True)


# 2. Load standardized financial statements
pl = pd.read_csv(
    processed_dir / "annual_pl_2020_2025_standardized.csv"
)

bs = pd.read_csv(
    processed_dir / "annual_bs_2020_2025_standardized.csv"
)

cf = pd.read_csv(
    processed_dir / "annual_cf_2020_2025_standardized.csv"
)

datasets = {
    "PL": pl,
    "BS": bs,
    "CF": cf
}


# 3. Validate essential dataset columns
required_columns = {
    "year",
    "standard_metric",
    "selected_value",
    "unit",
    "selected_source"
}

for statement, df in datasets.items():

    assert required_columns.issubset(df.columns), (
        f"Missing required columns in {statement}"
    )

    assert not df.duplicated(
        ["year", "standard_metric"]
    ).any(), (
        f"Duplicate metric-year records in {statement}"
    )


# 4. Define financial metric lookups
def get_metric(df, year, metric):

    matched = df.loc[
        (df["year"] == year)
        & (df["standard_metric"] == metric)
    ]

    if matched.empty:
        return None

    assert len(matched) == 1, (
        f"Multiple records found: {year}, {metric}"
    )

    return matched.iloc[0]


# 5. Compare two financial metrics
def compare_metrics(
    year,
    check_name,
    left_statement,
    left_metric,
    right_statement,
    right_metric,
    tolerance=0.01,
    right_multiplier=1.0,
    definition_equivalent=True
):

    left = get_metric(
        datasets[left_statement],
        year,
        left_metric
    )

    right = get_metric(
        datasets[right_statement],
        year,
        right_metric
    )

    record = {
        "year": year,
        "check_name": check_name,
        "left_statement": left_statement,
        "left_metric": left_metric,
        "right_statement": right_statement,
        "right_metric": right_metric,
        "left_value": None,
        "right_value": None,
        "adjusted_right_value": None,
        "difference_eur_million": None,
        "tolerance_eur_million": tolerance,
        "comparison_status": None,
        "validation_passed": None,
        "reason": None,
        "reason_detail": None,
        "left_source": None,
        "right_source": None
    }

    if left is None or right is None:

        record["comparison_status"] = "NOT_AVAILABLE"
        record["reason"] = "METRIC_NOT_AVAILABLE"

        record["reason_detail"] = (
            f"The requested metric-year comparison "
            f"cannot be performed for FY {year} because "
            "one or both observations are unavailable "
            "in the selected standardized datasets. "
            "This is a coverage limitation, not a "
            "numerical reconciliation failure."
        )

        return record

    assert left["unit"] == "EUR million"
    assert right["unit"] == "EUR million"

    left_value = float(left["selected_value"])
    right_value = float(right["selected_value"])

    adjusted_right = right_value * right_multiplier
    difference = left_value - adjusted_right

    record["left_value"] = left_value
    record["right_value"] = right_value
    record["adjusted_right_value"] = adjusted_right
    record["difference_eur_million"] = difference

    record["left_source"] = left["selected_source"]
    record["right_source"] = right["selected_source"]

    if definition_equivalent:

        passed = abs(difference) <= tolerance

        record["validation_passed"] = bool(passed)

        if abs(difference) <= 0.000001:

            record["comparison_status"] = "EXACT_MATCH"
            record["reason"] = "CROSS_STATEMENT_EXACT_MATCH"

        elif passed:

            record["comparison_status"] = (
                "NUMERICALLY_COMPATIBLE"
            )

            record["reason"] = (
                "CROSS_STATEMENT_PRECISION_DIFFERENCE"
            )

        else:

            record["comparison_status"] = (
                "CROSS_STATEMENT_MISMATCH"
            )

            record["reason"] = (
                "CROSS_STATEMENT_DIFFERENCE"
            )

        record["reason_detail"] = (
            f"FY {year} {check_name}: "
            f"{left_statement} reports "
            f"{left_value:.6f} EUR million, while "
            f"{right_statement} reports "
            f"{right_value:.6f} EUR million. "
            f"The adjusted difference is "
            f"{difference:+.6f} EUR million. "
            f"The comparison uses a tolerance of "
            f"{tolerance:.6f} EUR million. "
            + (
                "The selected values are numerically "
                "consistent within this tolerance. "
                "This does not independently confirm "
                "the accuracy of the underlying sources."
                if passed else
                "The difference exceeds the tolerance "
                "and requires source-level investigation."
            )
        )

    else:

        compatible = abs(difference) <= tolerance

        record["comparison_status"] = (
            "NUMERICALLY_COMPATIBLE_DEFINITION_REVIEW"
            if compatible else
            "DEFINITION_REVIEW_REQUIRED"
        )

        record["reason"] = (
            "METRIC_DEFINITION_DIFFERENCE"
        )

        record["reason_detail"] = (
            f"FY {year} depreciation comparison: "
            f"the P&L value is "
            f"{left_value:.6f} EUR million, while "
            f"the Cash Flow value is "
            f"{right_value:.6f} EUR million. "
            "The Cash Flow sign is reversed for "
            "numerical comparison, producing a "
            f"difference of {difference:+.6f} "
            "EUR million. The P&L metric includes "
            "depreciation, amortization and impairment "
            "losses, whereas the Cash Flow metric is "
            "labelled depreciation/amortization. "
            "These definitions are not assumed to "
            "be identical. "
            + (
                "The values are numerically compatible "
                "within the tested tolerance, but "
                "definition equivalence remains unverified."
                if compatible else
                "The difference requires further review "
                "of the metric definitions and source notes."
            )
        )

    return record


# 6. Define cross-statement checks
audit_records = []

for year in range(2020, 2026):

    # EBIT: Income Statement versus Cash Flow
    audit_records.append(
        compare_metrics(
            year=year,
            check_name="EBIT_PL_VS_CF",
            left_statement="PL",
            left_metric="ebit",
            right_statement="CF",
            right_metric="ebit"
        )
    )

    # EBIT: Income Statement versus Balance Sheet worksheet
    audit_records.append(
        compare_metrics(
            year=year,
            check_name="EBIT_PL_VS_BS",
            left_statement="PL",
            left_metric="ebit",
            right_statement="BS",
            right_metric="ebit"
        )
    )

    # Depreciation: P&L versus Cash Flow
    audit_records.append(
        compare_metrics(
            year=year,
            check_name="DEPRECIATION_PL_VS_CF",
            left_statement="PL",
            left_metric="depreciation_amortization_impairment",
            right_statement="CF",
            right_metric="depreciation_amortization",
            right_multiplier=-1.0,
            definition_equivalent=False
        )
    )


# 7. Build the cross-statement audit
cross_audit = pd.DataFrame(audit_records)

assert len(cross_audit) == 18, (
    "Unexpected cross-statement audit record count."
)

assert not cross_audit.duplicated(
    ["year", "check_name"]
).any(), (
    "Duplicate cross-statement audit records."
)


# 8. Display comparison results
print("\nCROSS-STATEMENT VALIDATION RESULTS:")

print(
    cross_audit[
        [
            "year",
            "check_name",
            "left_value",
            "adjusted_right_value",
            "difference_eur_million",
            "comparison_status"
        ]
    ].to_string(index=False)
)


# 9. Display status summary
print("\nCROSS-STATEMENT STATUS SUMMARY:")

print(
    cross_audit["comparison_status"].value_counts()
)


# 10. Identify numerical validation failures
failed_checks = cross_audit.loc[
    cross_audit["validation_passed"] == False
]

print("\nFAILED NUMERICAL CHECKS:")

if failed_checks.empty:
    print("None")
else:
    print(
        failed_checks[
            [
                "year",
                "check_name",
                "difference_eur_million",
                "reason_detail"
            ]
        ].to_string(index=False)
    )


# 11. Identify metric definition review items
definition_reviews = cross_audit.loc[
    cross_audit["reason"] == "METRIC_DEFINITION_DIFFERENCE"
]

print("\nMETRIC DEFINITION REVIEW:")

print(
    definition_reviews[
        [
            "year",
            "check_name",
            "difference_eur_million",
            "comparison_status"
        ]
    ].to_string(index=False)
)


# 12. Export detailed cross-statement audit
output_path = (
    audit_dir
    / "cross_statement_validation_2020_2025.csv"
)

cross_audit.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)


# 13. Display final summary
print("\nCROSS-STATEMENT VALIDATION SUMMARY:")

print("Total comparison records:", len(cross_audit))

print(
    "Numerical checks performed:",
    int(cross_audit["validation_passed"].notna().sum())
)

print(
    "Numerical checks passed:",
    int((cross_audit["validation_passed"] == True).sum())
)

print(
    "Numerical checks failed:",
    len(failed_checks)
)

print(
    "Definition review records:",
    len(definition_reviews)
)

print(
    "Unavailable comparisons:",
    int(
        (cross_audit["comparison_status"] == "NOT_AVAILABLE").sum()
    )
)

print("\nCROSS-STATEMENT AUDIT EXPORTED:")
print(output_path)
