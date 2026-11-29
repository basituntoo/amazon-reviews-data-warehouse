
import getpass
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import URL


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SQL_FILES = [
    PROJECT_ROOT / "sql" / "gold" / "01_create_gold_tables.sql",
    PROJECT_ROOT / "sql" / "gold" / "02_load_gold_tables.sql",
]

DATABASE = "amazon_reviews_dw"
DB_USER = "postgres"
DB_HOST = "localhost"
DB_PORT = 5432


# --------------------------------------------------
# 2. DATABASE CONNECTION
# --------------------------------------------------

def create_database_connection():

    password = getpass.getpass(
        "Enter your PostgreSQL password: "
    )

    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=DB_USER,
        password=password,
        host=DB_HOST,
        port=DB_PORT,
        database=DATABASE,
    )

    engine = create_engine(connection_url)

    with engine.connect() as connection:
        connection.exec_driver_sql("SELECT 1")

    print("Successfully connected to PostgreSQL.")

    return engine


# --------------------------------------------------
# 3. EXECUTE SQL FILE
# --------------------------------------------------

def execute_sql_file(engine, sql_file):

    if not sql_file.exists():
        raise FileNotFoundError(
            f"SQL file not found: {sql_file}"
        )

    print(f"\nExecuting: {sql_file.name}")

    sql_content = sql_file.read_text(encoding="utf-8")

    connection = engine.raw_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(sql_content)

        connection.commit()

        cursor.close()

        print(f"Successfully executed: {sql_file.name}")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# --------------------------------------------------
# 4. MAIN GOLD PROCESS
# --------------------------------------------------

def main():

    print("Starting Gold transformation...")

    engine = create_database_connection()

    try:

        for sql_file in SQL_FILES:
            execute_sql_file(engine, sql_file)

        print("\nGOLD TRANSFORMATION COMPLETED!")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
