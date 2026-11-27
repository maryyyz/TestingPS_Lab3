import sqlite3
from contextlib import closing

from db import create_database


def test_create_database(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    create_database()

    database_path = tmp_path / "database.sqlite3"

    assert database_path.exists()

    with closing(sqlite3.connect(database_path)) as connection:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table'"
        )

        tables = {
            row[0] for row in cursor.fetchall()
        }

    assert {
        "user",
        "admin",
        "category",
        "product",
        "cart",
        "cart_items"
    }.issubset(tables)