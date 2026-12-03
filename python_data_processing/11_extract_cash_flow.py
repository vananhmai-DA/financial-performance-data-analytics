
import re
from pathlib import Path

import pandas as pd


# 1. Define project directories
project_dir = Path(__file__).resolve().parent.parent
statbook_dir = project_dir / "Data" / "Statbook"

# 2. Find all DHL Statbook files
statbook_files = sorted(statbook_dir.glob("*.xlsx"))

if not statbook_files:
    raise FileNotFoundError("No Statbook files found.")

print("\nSTATBOOK FILES FOUND:", len(statbook_files))

# 3. Initialize extracted records
all_records = []

# 4. Process each Statbook
for file_path in statbook_files:

    print(f"\nProcessing: {file_path.name}")

    df = pd.read_excel(
        file_path,
        sheet_name="CF Statement",
        header=None
    )

    # Identify fiscal-year columns
    fiscal_year_columns = {}

    for col in df.columns:
        header = str(df.iloc[1, col]).strip()

        match = re.fullmatch(r"FY\s+(20\d{2})", header)

        if match:
            year = int(match.group(1))

            if 2020 <= year <= 2025:
                fiscal_year_columns[col] = year

    print("Fiscal-year columns:", fiscal_year_columns)

    # Identify the source reporting year
    source_match = re.search(
        r"(20\d{2})\.xlsx$",
        file_path.name
    )

    if source_match is None:
        raise ValueError(
            f"Cannot identify source year: {file_path.name}"
        )

    source_year = int(source_match.group(1))

    # Extract annual financial indicators
    for col, year in fiscal_year_columns.items():

        temp = df.iloc[2:, [0, col]].copy()
        temp.columns = ["metric", "value"]

        temp = temp.dropna(subset=["metric"])

        temp["metric"] = (
            temp["metric"].astype(str).str.strip()
        )

        temp["value"] = pd.to_numeric(
            temp["value"],
            errors="coerce"
        )

        # Exclude empty rows and text-only footnotes
        temp = temp.dropna(subset=["value"])

        temp["year"] = year
        temp["source_file"] = file_path.name
        temp["source_year"] = source_year

        all_records.append(temp)

# 5. Combine extracted records
if not all_records:
    raise ValueError(
        "No annual Cash Flow observations were extracted."
    )

cash_flow_all = pd.concat(
    all_records,
    ignore_index=True
)

# 6. Validate source-level uniqueness
duplicates = cash_flow_all.duplicated(
    subset=["year", "metric", "source_file"]
).sum()

assert duplicates == 0, (
    "Duplicate fiscal-year metric-source records found."
)

# 7. Display extraction summary
print("\nCASH FLOW EXTRACTION SUMMARY:")
print("Total records:", len(cash_flow_all))

print("\nRECORDS BY YEAR:")
print(cash_flow_all.groupby("year").size())

print("\nUNIQUE METRICS BY YEAR:")
print(
    cash_flow_all.groupby("year")["metric"].nunique()
)

# 8. Inspect source coverage
source_coverage = (
    cash_flow_all
    .groupby(["year", "metric"])["source_file"]
    .nunique()
)

print("\nSOURCE COVERAGE:")
print("Single-source metrics:", (source_coverage == 1).sum())
print("Multi-source metrics:", (source_coverage > 1).sum())

# 9. Inspect historical metric labels
print("\nALL CASH FLOW METRIC LABELS:")
for metric in sorted(cash_flow_all["metric"].unique()):
    print("-", metric)

print("\nEXTRACTION COMPLETED.")
