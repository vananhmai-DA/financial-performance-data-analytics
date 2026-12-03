
import csv
import os
from decimal import Decimal, InvalidOperation
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import MetaData, Table, create_engine, func, select
from sqlalchemy.engine import URL


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "Data" / "processed"

DATASETS = {
    "profit_and_loss": ("annual_pl_2020_2025_standardized.csv", 126),
    "balance_sheet": ("annual_bs_2020_2025_standardized.csv", 263),
    "cash_flow": ("annual_cf_2020_2025_standardized.csv", 78),
}

NUMERIC_COLUMNS = {
    "selected_value",
    "original_value",
    "revised_value",
    "difference",
}

INTEGER_COLUMNS = {"year", "source_year"}


def read_financial_data(file_path):
    with file_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames

        if not columns:
            raise ValueError(f"Missing CSV headers: {file_path.name}")

        records = []

        for row in reader:
            record = {}

            for column, value in row.items():
                if column is None or value is None:
                    raise ValueError(f"Malformed CSV: {file_path.name}")

                if value == "":
                    record[column] = None
                elif column in INTEGER_COLUMNS:
                    record[column] = int(value)
                elif column in NUMERIC_COLUMNS:
                    try:
                        number = Decimal(value)
                    except InvalidOperation as exc:
                        raise ValueError(
                            f"Invalid numeric value in {column}: {value}"
                        ) from exc

                    if not number.is_finite():
                        raise ValueError(f"Non-finite value in {column}")

                    record[column] = number
                else:
                    record[column] = value

            records.append(record)

    return columns, records


def validate_records(table_name, records, expected_count):
    if len(records) != expected_count:
        raise ValueError(f"Unexpected record count: {table_name}")

    keys = [(row["year"], row["standard_metric"]) for row in records]

    if len(keys) != len(set(keys)):
        raise ValueError(f"Duplicate financial keys: {table_name}")

    for record in records:
        if record["year"] not in range(2020, 2026):
            raise ValueError(f"Unexpected financial year: {table_name}")

        if not record["standard_metric"] or record["selected_value"] is None:
            raise ValueError(f"Missing required financial data: {table_name}")


def main():
    load_dotenv(PROJECT_ROOT / ".env")

    url = URL.create(
        "postgresql+psycopg",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME"),
    )

    engine = create_engine(url)
    metadata = MetaData(schema="financial")
    prepared = {}

    try:
        for table_name, (filename, expected_count) in DATASETS.items():
            columns, records = read_financial_data(DATA_DIR / filename)
            validate_records(table_name, records, expected_count)
            prepared[table_name] = (columns, records)

            print(f"CSV validation passed: {table_name} ({len(records)} records)")

        with engine.begin() as connection:
            for table_name, (columns, records) in prepared.items():
                table = Table(
                    table_name,
                    metadata,
                    autoload_with=connection,
                )

                database_columns = [column.name for column in table.columns]

                if columns != database_columns:
                    raise ValueError(f"Column mismatch: {table_name}")

                existing_count = connection.execute(
                    select(func.count()).select_from(table)
                ).scalar_one()

                if existing_count != 0:
                    raise ValueError(f"Target table is not empty: {table_name}")

                connection.execute(table.insert(), records)

                stored_rows = connection.execute(
                    select(table).order_by(
                        table.c.year,
                        table.c.standard_metric,
                    )
                ).mappings().all()

                expected_rows = sorted(
                    records,
                    key=lambda row: (row["year"], row["standard_metric"]),
                )

                if len(stored_rows) != len(expected_rows):
                    raise ValueError(f"Record count mismatch: {table_name}")

                for stored, expected in zip(stored_rows, expected_rows):
                    if any(stored[column] != expected[column] for column in columns):
                        raise ValueError(f"Data mismatch: {table_name}")

                print(f"PostgreSQL validation passed: {table_name}")

        print("DATA LOAD SUCCESSFUL: 467 records verified")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
