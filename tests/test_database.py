import json
import pytest

from database import (
    create_table,
    insert_classification,
    fetch_classifications,
    fetch_classification_by_id,
)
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

def test_insert_classification(tmp_path):
    cursor = None
    connection = None
    db_path = tmp_path / "classifications_temp.db"
    try:
        create_table(db_path)
        message = "there is a bug "
        category = "Technical issue"
        scores = {"Technical issue": 1, "Billing issue": 0}
        matched_keywords = { "Technical issue": ["bug"], "Billing issue": []}
        record = insert_classification(message, category, scores, matched_keywords,db_path)
        assert isinstance(record, int)
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM classifications ORDER BY id DESC LIMIT 1;")
        last_record = cursor.fetchone()
        #test The ID corresponds to the inserted database record
        assert record == last_record[0]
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
        first_record = insert_classification(message, category, scores, matched_keywords,db_path)
        # insert the second row with the same parameters' values
        second_record = insert_classification(message, category, scores, matched_keywords,db_path)
        assert isinstance(first_record, int)
        assert isinstance(second_record, int)
        assert first_record != second_record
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

def test_fetch_classifications_with_multiple_records(tmp_path):
    cursor = None
    connection = None
    db_path = tmp_path / "classifications_temp.db"
    try:
        create_table(db_path)
        message1 = "there is a bug "
        category1 = "Technical issue"
        scores1 = {"Technical issue": 1, "Billing issue": 0}
        matched_keywords1 = {"Technical issue": ["bug"], "Billing issue": []}
        insert_classification(message1, category1, scores1, matched_keywords1, db_path)
        message2 = "i want a refund on ly billing"
        category2 = "Billing issue"
        scores2 = {"Technical issue": 0, "Billing issue": 2}
        matched_keywords2 = {"Technical issue": [], "Billing issue": ["refund", "billing"]}
        insert_classification(message2, category2, scores2, matched_keywords2, db_path)
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()
        records_list = fetch_classifications(db_path)
        cursor.execute("SELECT COUNT(*) FROM classifications")
        nbr_records = cursor.fetchone()
        assert nbr_records[0] == len(records_list)
        assert records_list[0]["id"] == 1
        assert records_list[1]["id"] == 2
        expected_records = [
            (message1, category1, scores1, matched_keywords1),
            (message2, category2, scores2, matched_keywords2)
        ]
        for record, expected in zip(records_list, expected_records):
            assert record["message"] == expected[0]
            assert record["category"] == expected[1]
            assert record["scores"] == expected[2]
            assert record["matched_keywords"] == expected[3]
            assert isinstance(record["scores"], dict)
            assert isinstance(record["matched_keywords"], dict)
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()

def test_fetch_classifications_with_no_records(tmp_path):
    db_path = tmp_path / "classifications_temp.db"
    create_table(db_path)
    records_list = fetch_classifications(db_path)
    assert records_list == []

def test_fetch_classification_by_id_exist(tmp_path):
    db_path = tmp_path / "classifications_temp.db"
    create_table(db_path)
    message1 = "there is a bug "
    category1 = "Technical issue"
    scores1 = {"Technical issue": 1, "Billing issue": 0}
    matched_keywords1 = {"Technical issue": ["bug"], "Billing issue": []}
    insert_classification(message1, category1, scores1, matched_keywords1, db_path)
    record_id1 = fetch_classification_by_id(1, db_path)
    assert record_id1["id"] == 1
    assert isinstance(record_id1, dict)
    assert record_id1["message"] == message1
    assert record_id1["scores"] == scores1
    assert record_id1["category"] == category1
    assert record_id1["matched_keywords"] == matched_keywords1
    assert isinstance(record_id1["scores"], dict)
    assert record_id1["created_at"] is not None

def test_fetch_classification_by_id_no_record(tmp_path):
    db_path = tmp_path / "classifications_temp.db"
    create_table(db_path)
    record_id1 = fetch_classification_by_id(1, db_path)
    assert record_id1 is None
