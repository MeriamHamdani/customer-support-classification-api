import json
import sqlite3

import logging
logger = logging.getLogger(__name__)


####### create the connection and the executor which will execute our sql queries
def create_table(db_path="classifications.db"):
    connection = None
    cursor = None
    try:
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()
        ####### create the table if not exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS classifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL,
                category TEXT NOT NULL,
                scores TEXT NOT NULL,
                matched_keywords TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.commit()
    except sqlite3.Error:
        if connection is not None:
            connection.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


####### insert into the table new record
def insert_classification(message, category, scores, matched_keywords, db_path="classifications.db"):
    connection = None
    cursor = None
    try:
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()
        scores_json = json.dumps(scores)
        matched_keywords_json = json.dumps(matched_keywords)
        cursor.execute(
            """INSERT INTO classifications
            (message, category, scores, matched_keywords)
            VALUES (?, ?, ?, ?)""",
            (message, category, scores_json, matched_keywords_json)
        )
        connection.commit()
        inserted_record_id = cursor.lastrowid
        return inserted_record_id
    except sqlite3.Error:
        if connection is not None:
            connection.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()

####### return all the records from the table
def fetch_classifications(db_path="classifications.db"):
    cursor = None
    connection = None
    try:
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM classifications ORDER BY id")
        all_records_tuple = cursor.fetchall() #a list of tuples
        if not all_records_tuple:
            logger.info("No records found! The table is still empty")
            return []
        all_records_list = []
        for record in all_records_tuple:
            record_dict = {}
            record_dict["id"] = record[0]
            record_dict["message"] = record[1]
            record_dict["category"] = record[2]
            scores = json.loads(record[3])
            matched_keywords = json.loads(record[4])
            record_dict["scores"] = scores
            record_dict["matched_keywords"] = matched_keywords
            record_dict["created_at"] = record[5]
            all_records_list.append(record_dict)
        return all_records_list
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()

####### return a specific record by its ID from the table
def fetch_classification_by_id(classification_id, db_path="classifications.db"):
    cursor = None
    connection = None
    try:
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM classifications WHERE id = ?",
            (classification_id,))
        record = cursor.fetchone()
        if record is None:
            logger.info("No record found with this ID!")
            return None
        record_dict = {}
        record_dict["id"] = record[0]
        record_dict["message"] = record[1]
        record_dict["category"] = record[2]
        record_dict["scores"] = json.loads(record[3])
        record_dict["matched_keywords"] = json.loads(record[4])
        record_dict["created_at"] = record[5]
        return record_dict
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()






""" ####### select last record
cursor.execute("SELECT * FROM classifications ORDER BY id DESC LIMIT 1;")
last_record = cursor.fetchone()
print(f"matched_keywords_last_record is {matched_keywords_last_record} and the type is {type(matched_keywords_last_record)}")

####### update a record
cursor.execute(""UPDATE classifications SET category= ? WHERE id= ? "", ("Technical issue",4 ))
connection.commit()

####### delete a record
cursor.execute(""DELETE FROM classifications WHERE id=? "", (4,))
connection.commit()

####### select all records
cursor.execute("SELECT * FROM classifications")
result = cursor.fetchall()
print(result)

####### rollback a transaction
scores_rollback = {
    "Technical issue": 0,
    "Billing issue": 0
}
matched_keywords_rollback = {
    "Technical issue": [],
    "Billing issue": []
}
scores__rollback_json = json.dumps(scores_rollback)
matched_keywords__rollback_json = json.dumps(matched_keywords_rollback)
cursor.execute("INSERT INTO classifications (message, category, scores, matched_keywords) "
               "VALUES (?,?,?,?)", ("Testing rollback","General question",scores__rollback_json, matched_keywords__rollback_json ), )
connection.rollback()
cursor.execute("SELECT * FROM classifications WHERE message = ?", ("Testing rollback",))
uncommitted_record = cursor.fetchone()
print(f'the uncommitted record is {uncommitted_record}')

####### test a negative scenario with rollback a transaction
try:
    cursor.execute("INSERT INTO classifications (message, category, scores, matched_keywords)  "
                   "Values (?,?,?,?)", ("Transaction test2","General question",scores__rollback_json, matched_keywords__rollback_json ))
    cursor.execute(
        "INSERT INTO classifications (message, category, scores, matched_keywords) "
        "VALUES (?, ?, ?, ?)",
        ("Invalid transaction", None, "{}", "{}")
    )
    connection.commit()
except sqlite3.Error as e:
    connection.rollback()
    print(e)

cursor.execute("SELECT * FROM classifications WHERE message = ?", ("Transaction test2",))
uncommitted_record2 = cursor.fetchone()
print(f'the uncommitted record 2 is {uncommitted_record2}')



cursor.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
results = cursor.fetchall()
print(results)


cursor.close()
connection.close()"""