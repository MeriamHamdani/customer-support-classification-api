import json
from email import message

from database import create_table, insert_classification
import sqlite3

def test_create_table(tmp_path):
    cursor = None
    connection = None
    db_path = tmp_path/"classifications_temp.db"
    try:
        create_table(db_path)
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            ('classifications',))
        row = cursor.fetchone()[0]
        assert row == "classifications"
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()

def test_insert_classifications(tmp_path):
    cursor = None
    connection = None
    db_path = tmp_path / "classifications_temp.db"
    try:
        create_table(db_path)
        message = "there is a bug "
        category = "Technical issue"
        scores = {"Technical issue": 1, "Billing issue": 0}
        matched_keywords = { "Technical issue": ["bug"], "Billing issue": []}
        insert_classification(message, category, scores, matched_keywords,db_path)
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM classifications ORDER BY id DESC LIMIT 1;")
        last_record = cursor.fetchone()
        print(last_record)
        assert last_record is not None
        assert last_record[1] == message
        assert last_record[2] == category
        assert last_record[3] == json.dumps(scores)
        assert last_record[4] == json.dumps(matched_keywords)

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


