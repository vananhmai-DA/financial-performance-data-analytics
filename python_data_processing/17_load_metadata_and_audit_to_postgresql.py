
import csv
import os
from decimal import Decimal, InvalidOperation
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import MetaData, Table, create_engine, func, select
from sqlalchemy.engine import URL


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASETS = {
    "metadata": {
        "pl_data_dictionary": 21,
        "bs_data_dictionary": 48,
        "cf_data_dictionary": 13,
    },
    "audit": {
        "bs_financial_validation_results": 24,
        "bs_fy2022_adjustment_audit": 25,
        "bs_source_reconciliation_2020_2025": 172,
        "cf_financial_validation_results": 18,
        "cf_source_reconciliation_2020_2025": 56,
        "cross_statement_validation_2020_2025": 18,
        "financial_validation_results": 6,
        "pl_metric_naming_audit": 10,
        "pl_source_reconciliation": 83,
    },
}

NUMERIC_COLUMNS = {
    "original_value",
    "revised_value",
    "later_value",
    "left_value",
    "right_value",
    "adjusted_right_value",
    "value",
    "difference",
    "absolute_difference",
    "difference_eur_million",
    "tolerance_eur_million",
    "EBIT_RECONCILIATION",
    "EBT_RECONCILIATION",
    "NET_PROFIT_RECONCILIATION",
}

INTEGER_COLUMNS = {"year", "first_year", "last_year"}
BOOLEAN_COLUMNS = {"validation_passed"}


def convert_value(column, value):
    if value == "":
        return None

    if column in INTEGER_COLUMNS:
        return int(value)

    if column in BOOLEAN_COLUMNS:
        if value.lower() == "true":
            return True
        if value.lower() == "false":
            return False
        raise ValueError(f"Invalid Boolean: {column}={value}")

    if column in NUMERIC_COLUMNS:
        try:
            number = Decimal(value)
        except InvalidOperation as exc:
            raise ValueError(f"Invalid numeric value: {column}={value}") from exc

        if not number.is_finite():
            raise ValueError(f"Non-finite numeric value: {column}={value}")

        return number

    return value


def read_csv(file_path):
    with file_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError(f"Missing CSV headers: {file_path.name}")

        columns = reader.fieldnames
        records = []

        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Malformed CSV: {file_path.name}")

            records.append({
                column: convert_value(column, value)
                for column, value in row.items()
            })

    return columns, records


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
    prepared = {}

    try:
        for schema, tables in DATASETS.items():
            for table_name, expected_count in tables.items():
                file_path = PROJECT_ROOT / "Data" / schema / f"{table_name}.csv"
                columns, records = read_csv(file_path)

                if len(records) != expected_count:
                    raise ValueError(f"Unexpected record count: {schema}.{table_name}")

                prepared[(schema, table_name)] = (columns, records)

                print(f"CSV validation passed: {schema}.{table_name} ({len(records)} records)")

        with engine.begin() as connection:
            for (schema, table_name), (columns, records) in prepared.items():
                table = Table(
                    table_name,
                    MetaData(schema=schema),
                    autoload_with=connection,
                )

                database_columns = [
                    column.name
                    for column in table.columns
                    if column.name != "audit_id"
                ]

                if columns != database_columns:
                    raise ValueError(f"Column mismatch: {schema}.{table_name}")

                existing_count = connection.execute(
                    select(func.count()).select_from(table)
                ).scalar_one()

                if existing_count != 0:
                    raise ValueError(f"Target table is not empty: {schema}.{table_name}")

                connection.execute(table.insert(), records)

                stored_records = connection.execute(
                    select(table)
                ).mappings().all()

                if len(stored_records) != len(records):
                    raise ValueError(f"Record count mismatch: {schema}.{table_name}")

                normalized_stored = [
                    tuple(record[column] for column in columns)
                    for record in stored_records
                ]

                normalized_expected = [
                    tuple(record[column] for column in columns)
                    for record in records
                ]

                if sorted(normalized_stored, key=str) != sorted(normalized_expected, key=str):
                    raise ValueError(f"Data mismatch: {schema}.{table_name}")

                print(f"PostgreSQL validation passed: {schema}.{table_name}")

        print("DATA LOAD SUCCESSFUL: 494 metadata and audit records verified")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
