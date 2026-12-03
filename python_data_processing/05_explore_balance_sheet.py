
import pandas as pd
from pathlib import Path

# 1. Define project directories
project_dir = Path(__file__).resolve().parent.parent

file_path = (
    project_dir
    / "Data"
    / "Statbook"
    / "DHL-Group-Statbook-Q4-FY-2025.xlsx"
)

# 2. Read the Balance Sheet worksheet
df = pd.read_excel(
    file_path,
    sheet_name="Balance Sheet",
    header=None
)

# 3. Display worksheet dimensions
print("\nBALANCE SHEET DIMENSIONS:")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

# 4. Inspect the first 25 rows
print("\nFIRST 25 ROWS:")
print(df.head(25).to_string())

# 5. Inspect the final 15 rows
print("\nLAST 15 ROWS:")
print(df.tail(15).to_string())


# 6. Identify year-end balance sheet columns
year_end_columns = {}

for col in df.columns:
    header = str(df.iloc[1, col]).strip()

    if header in ["Q4 2024", "Q4 2025"]:
        year_end_columns[col] = int(header.split()[-1])

print("\nYEAR-END COLUMNS:")
print(year_end_columns)

# 7. Extract year-end balance sheet metrics
balance_sheet_records = []

for col, year in year_end_columns.items():

    temp = df.iloc[2:, [0, col]].copy()
    temp.columns = ["metric", "value"]

    # Remove rows without metric names
    temp = temp.dropna(subset=["metric"])

    # Convert reported values to numeric
    temp["value"] = pd.to_numeric(
        temp["value"],
        errors="coerce"
    )

    # Remove footnotes and non-numeric rows
    temp = temp.dropna(subset=["value"])

    # Add fiscal year
    temp["year"] = year

    balance_sheet_records.append(temp)

# 8. Combine extracted observations
balance_sheet_long = pd.concat(
    balance_sheet_records,
    ignore_index=True
)

# 9. Reorder columns
balance_sheet_long = balance_sheet_long[
    ["year", "metric", "value"]
]

# 10. Display extraction results
print("\nYEAR-END BALANCE SHEET DATA:")
print(balance_sheet_long.to_string(index=False))

print("\nRECORDS BY YEAR:")
print(balance_sheet_long.groupby("year").size())


# 11. Create a year-end balance sheet comparison table
balance_sheet_wide = balance_sheet_long.pivot(
    index="year",
    columns="metric",
    values="value"
)

# 12. Calculate the accounting equation difference
balance_sheet_wide["accounting_difference"] = (
    balance_sheet_wide["Total assets"]
    - balance_sheet_wide["Total equity and liabilities"]
)

# 13. Apply a preliminary validation tolerance
tolerance = 0.001  # EUR million

balance_sheet_wide["validation_passed"] = (
    balance_sheet_wide["accounting_difference"].abs()
    <= tolerance
)

# 14. Display the validation results
print("\nBALANCE SHEET RECONCILIATION:")
print(
    balance_sheet_wide[
        [
            "Total assets",
            "Total equity and liabilities",
            "accounting_difference",
            "validation_passed"
        ]
    ].to_string()
)

# 15. Validate the accounting equation
assert balance_sheet_wide["validation_passed"].all(), (
    "Balance sheet accounting equation failed."
)

print("\nBALANCE SHEET VALIDATION PASSED.")
