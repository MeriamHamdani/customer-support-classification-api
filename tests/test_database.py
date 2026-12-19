import json
import pytest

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

def test_insert_invalid_classification(tmp_path):
    cursor = None
    connection = None
    db_path = tmp_path / "classifications_temp.db"
    try:
        create_table(db_path)
        message = "there is a bug "
        category = None
        scores = {"Technical issue": 1, "Billing issue": 0}
        matched_keywords = {"Technical issue": ["bug"], "Billing issue": []}
        with pytest.raises(sqlite3.Error):
            insert_classification(message, category, scores, matched_keywords,db_path)
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM classifications ORDER BY id DESC LIMIT 1;")
        assert cursor.fetchone() is None
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()

#IMPORTANT NOTE: it is not necessary here to use parametrized test, the purpose was to launch in
#the same test two inserts, but the parametrized test launches two seperate tests so in the
#end just one insert in the test will be executed and this is why I kept it as it is
#and just added the call of insert method twice with the same values
@pytest.mark.parametrize(argnames="message, category, scores, matched_keywords",
                         argvalues=[
                             ("there is a crash and a bug","Technical issue", {'Technical issue': 2, 'Billing issue': 0}, {"Technical issue": ["crash", "bug" ], "Billing issue": []}),
                             ("there is a bug in the payment", "Multiple categories",{'Technical issue': 1, 'Billing issue': 1}, {"Technical issue": ["bug"], "Billing issue": ["payment"]})
                         ],
                        ids=["technical_issue", "multiple_categories"])
def test_insert_two_valid_classifications(message, category, scores, matched_keywords, tmp_path):
    cursor = None
    connection = None
    db_path = tmp_path / "classifications_temp.db"
    try:
        create_table(db_path)
        #insert the first row
        insert_classification(message, category, scores, matched_keywords,db_path)
        # insert the second row with the same parameters' values
        insert_classification(message, category, scores, matched_keywords,db_path)
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM classifications")
        nbr_records = cursor.fetchone()
        assert nbr_records[0] == 2
        cursor.execute("SELECT * FROM classifications ORDER BY id DESC LIMIT 2;")
        records = cursor.fetchall()
        assert records[0][0] != records[1][0]
        assert len(records) == 2
        for record in records:
            assert record[1] == message
            assert record[2] == category
            assert record[3] == json.dumps(scores)
            assert record[4] == json.dumps(matched_keywords)
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()




