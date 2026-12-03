
import pandas as pd
from pathlib import Path

# 1. Define the project root directory
project_dir = Path(__file__).resolve().parent.parent

# 2. Define the path to the DHL 2025 Statbook
file_path = (
    project_dir
    / "Data"
    / "Statbook"
    / "DHL-Group-Statbook-Q4-FY-2025.xlsx"
)

# 3. Load the Excel workbook and list all worksheets
excel_file = pd.ExcelFile(file_path)

print("AVAILABLE WORKSHEETS:")
for sheet in excel_file.sheet_names:
    print(sheet)

# 4. Read the P&L worksheet without assigning column headers
df = pd.read_excel(
    file_path,
    sheet_name="P&L",
    header=None
)

# 5. Display the first 10 rows to inspect the data structure
print("\nFIRST 10 ROWS OF THE P&L WORKSHEET:")
print(df.head(10).to_string())


# 6. Extract financial metrics for FY 2024 and FY 2025
annual_pl = df.iloc[2:, [0, 6, 15]].copy()

# 7. Assign meaningful column names
annual_pl.columns = ["metric", "FY_2024", "FY_2025"]

# 8. Remove rows without financial metric names
annual_pl = annual_pl.dropna(subset=["metric"])

# 9. Convert annual financial values to numeric data types
annual_pl["FY_2024"] = pd.to_numeric(
    annual_pl["FY_2024"], errors="coerce"
)

annual_pl["FY_2025"] = pd.to_numeric(
    annual_pl["FY_2025"], errors="coerce"
)

# 10. Remove footnotes and rows without numeric values
annual_pl = annual_pl.dropna(
    subset=["FY_2024", "FY_2025"],
    how="all"
)

# 11. Reset the DataFrame index
annual_pl = annual_pl.reset_index(drop=True)

# 12. Display the cleaned financial data
print("\nCLEANED ANNUAL P&L DATA:")
print(annual_pl.to_string(index=False))

# 13. Count the number of extracted financial metrics
print("\nNUMBER OF METRICS:", len(annual_pl))


# 14. Transform the annual P&L data from wide to long format
annual_pl_long = annual_pl.melt(
    id_vars=["metric"],
    value_vars=["FY_2024", "FY_2025"],
    var_name="period",
    value_name="value"
)

# 15. Extract the fiscal year from the period label
annual_pl_long["year"] = (
    annual_pl_long["period"]
    .str.replace("FY_", "", regex=False)
    .astype(int)
)

# 16. Remove the original period column
annual_pl_long = annual_pl_long.drop(columns=["period"])

# 17. Reorder the columns
annual_pl_long = annual_pl_long[["year", "metric", "value"]]

# 18. Sort the data by metric and year
annual_pl_long = annual_pl_long.sort_values(
    by=["metric", "year"]
).reset_index(drop=True)

# 19. Display the transformed dataset
print("\nTRANSFORMED ANNUAL P&L DATA:")
print(annual_pl_long.to_string(index=False))

print("\nNUMBER OF RECORDS:", len(annual_pl_long))

# 20. Validate the number of records
expected_records = len(annual_pl) * 2
actual_records = len(annual_pl_long)

assert actual_records == expected_records, (
    "Record count does not match."
)

# 21. Check for duplicate metric-year combinations
duplicate_count = annual_pl_long.duplicated(
    subset=["year", "metric"]
).sum()

assert duplicate_count == 0, (
    "Duplicate metric-year combinations found."
)

# 22. Check for missing financial values
missing_values = annual_pl_long["value"].isna().sum()

print("\nDATA VALIDATION RESULTS:")
print("Expected records:", expected_records)
print("Actual records:", actual_records)
print("Duplicate records:", duplicate_count)
print("Missing values:", missing_values)

# 23. Verify that the transformation preserved the values
for year in [2024, 2025]:
    source_values = annual_pl[f"FY_{year}"].reset_index(drop=True)

    transformed_values = (
        annual_pl_long.loc[
            annual_pl_long["year"] == year,
            ["metric", "value"]
        ]
        .set_index("metric")
        .reindex(annual_pl["metric"])["value"]
        .reset_index(drop=True)
    )

    pd.testing.assert_series_equal(
        source_values,
        transformed_values,
        check_names=False
    )

print("\nVALIDATION PASSED: All source values are preserved.")


# 24. Define standardized metric names and measurement units
metric_mapping = {
    "Revenue": ("revenue", "EUR million"),
    "Other operating income": (
        "other_operating_income", "EUR million"
    ),
    "Changes in inventories and work performed and capitalised": (
        "inventory_changes_capitalised_work", "EUR million"
    ),
    "Purchased goods and services": (
        "purchased_goods_services", "EUR million"
    ),
    "Staff costs": ("staff_costs", "EUR million"),
    "Other operating expenses": (
        "other_operating_expenses", "EUR million"
    ),
    "Net income from investments (equity method)": (
        "equity_method_income", "EUR million"
    ),
    "EBITDA": ("ebitda", "EUR million"),
    "Depreciation, amortization and impairment loss": (
        "depreciation_amortization_impairment", "EUR million"
    ),
    "Profit from operating activities (EBIT)": (
        "ebit", "EUR million"
    ),
    "EBIT margin (in%)": ("ebit_margin", "ratio"),
    "Net finance costs": (
        "net_finance_costs", "EUR million"
    ),
    "Profit before income taxes (EBT)": (
        "profit_before_tax", "EUR million"
    ),
    "Income taxes": ("income_taxes", "EUR million"),
    "Tax rate (in %)": ("effective_tax_rate", "ratio"),
    "Consolidated net profit for the period": (
        "consolidated_net_profit", "EUR million"
    ),
    "Non controlling interest": (
        "non_controlling_interest", "EUR million"
    ),
    "Net profit attributable to DPAG shareholders": (
        "net_profit_attributable_to_shareholders",
        "EUR million"
    ),
    "Basic EPS": ("basic_eps", "EUR/share"),
    "Number of shares (in m)": (
        "number_of_shares", "million shares"
    ),
    "# Employees (Full Time Equivalent)": (
        "employees_fte", "FTE"
    )
}

# 25. Remove leading and trailing spaces from metric names
annual_pl_long["metric"] = (
    annual_pl_long["metric"].str.strip()
)

# 26. Assign standardized metric names and units
annual_pl_long["metric_standard"] = (
    annual_pl_long["metric"].map(
        lambda x: metric_mapping.get(x, (x, "unclassified"))[0]
    )
)

annual_pl_long["unit"] = (
    annual_pl_long["metric"].map(
        lambda x: metric_mapping.get(x, (x, "unclassified"))[1]
    )
)

# 27. Identify metrics that still require classification
unclassified = annual_pl_long.loc[
    annual_pl_long["unit"] == "unclassified",
    "metric"
].unique()

print("\nMETRICS REQUIRING CLASSIFICATION:")
for metric in unclassified:
    print("-", metric)

print("\nSTANDARDIZED DATA PREVIEW:")
print(
    annual_pl_long[
        ["year", "metric_standard", "value", "unit"]
    ].head(15).to_string(index=False)
)

# 28. Validate the completeness of metric classification
unclassified_count = (
    annual_pl_long["unit"] == "unclassified"
).sum()

assert unclassified_count == 0, (
    f"{unclassified_count} records remain unclassified."
)

# 29. Validate standardized metric uniqueness
duplicate_standard_metrics = annual_pl_long.duplicated(
    subset=["year", "metric_standard"]
).sum()

assert duplicate_standard_metrics == 0, (
    "Duplicate standardized metric-year combinations found."
)

print("\nMETRIC STANDARDIZATION RESULTS:")
print("Total metrics:", annual_pl_long["metric_standard"].nunique())
print("Unclassified records:", unclassified_count)
print("Duplicate standardized records:", duplicate_standard_metrics)

print("\nSTANDARDIZATION PASSED.")



# 30. Create a data dictionary from the metric mapping
data_dictionary = pd.DataFrame(
    [
        {
            "original_metric": original,
            "standard_metric": standard,
            "unit": unit
        }
        for original, (standard, unit) in metric_mapping.items()
    ]
)

# 31. Create the metadata directory
metadata_dir = project_dir / "Data" / "metadata"
metadata_dir.mkdir(parents=True, exist_ok=True)

# 32. Export the data dictionary to CSV
output_path = metadata_dir / "pl_data_dictionary.csv"

data_dictionary.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

# 33. Confirm the export
print("\nDATA DICTIONARY EXPORTED:")
print(output_path)
print("Number of metrics:", len(data_dictionary))
