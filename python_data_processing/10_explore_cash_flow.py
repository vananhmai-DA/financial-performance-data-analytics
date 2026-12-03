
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

# 2. Load Excel workbook
excel_file = pd.ExcelFile(file_path)

print("\nAVAILABLE WORKSHEETS:")
for sheet in excel_file.sheet_names:
    print("-", sheet)

# 3. Identify possible Cash Flow worksheets
cash_flow_sheets = [
    sheet for sheet in excel_file.sheet_names
    if "cash" in sheet.lower()
    or "flow" in sheet.lower()
    or "cf" in sheet.lower()
]

assert cash_flow_sheets, (
    "No Cash Flow worksheet found."
)

print("\nCASH FLOW WORKSHEET CANDIDATES:")
print(cash_flow_sheets)

# 4. Inspect each Cash Flow worksheet
for sheet_name in cash_flow_sheets:

    df = pd.read_excel(
        file_path,
        sheet_name=sheet_name,
        header=None
    )

    print(f"\nWORKSHEET: {sheet_name}")
    print("Rows:", df.shape[0])
    print("Columns:", df.shape[1])

    print("\nFIRST 20 ROWS:")
    print(df.head(20).to_string())

    print("\nLAST 15 ROWS:")
    print(df.tail(15).to_string())
