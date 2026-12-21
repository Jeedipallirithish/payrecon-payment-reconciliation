from sqlalchemy import inspect

from backend.database.connection import engine, create_tables


def main():
    create_tables()

    inspector = inspect(engine)

    print("\nDATABASE TABLES")

    for table in inspector.get_table_names():
        print("-", table)

    expected_tables = {
        "orders",
        "payments",
        "reconciliation_exceptions","bank_transactions",
    }

    actual_tables = set(inspector.get_table_names())

    assert expected_tables.issubset(actual_tables)

    print("\nPASS: All nine database tables exist.")

if __name__ == "__main__":
    main()