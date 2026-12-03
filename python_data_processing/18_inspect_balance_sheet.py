import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

url = URL.create(
    "postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
)

engine = create_engine(url)

query = text("""
    SELECT
        table_schema,
        table_name,
        column_name,
        data_type,
        ordinal_position
    FROM information_schema.columns
    WHERE table_schema IN ('financial', 'analytics')
      AND table_name IN (
          'balance_sheet',
          'v_financial_kpi_annual',
          'v_kpi_catalog',
          'v_kpi_dependencies',
          'v_kpi_annual_values',
          'v_kpi_lineage'
      )
    ORDER BY table_schema, table_name, ordinal_position;
""")

try:
    with engine.connect() as connection:
        with connection.begin():
            connection.exec_driver_sql("SET TRANSACTION READ ONLY")
            rows = connection.execute(query).mappings().all()

    if not rows:
        print("No matching tables or views found.")

    current_table = None
    for row in rows:
        table = f"{row['table_schema']}.{row['table_name']}"
        if table != current_table:
            current_table = table
            print(f"\n--- {table} ---")

        print(
            f"{row['ordinal_position']}. "
            f"{row['column_name']} ({row['data_type']})"
        )

finally:
    engine.dispose()
