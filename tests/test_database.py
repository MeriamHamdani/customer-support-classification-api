from database import create_table
import sqlite3

def test_create_table():
    cursor = None
    connection = None
    try:
        create_table(db_path="classifications_temp.db")
        connection = sqlite3.connect("classifications_temp.db")
        cursor = connection.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", ('classifications',))
        row = cursor.fetchone()[0]
        print(row)
        assert row == "classifications"
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()

