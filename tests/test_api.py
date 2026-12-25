import pytest
from fastapi.testclient import TestClient
from app.api import app, create_app
from database import fetch_classification_by_id, fetch_classifications

client = TestClient(app)
def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_classify_empty_message():
    response = client.post("/classify", json={"message": ""})
    assert response.status_code == 422
    assert response.json() == {"detail": "Please enter a non-empty message!"}

def test_classify_invalid_data_type():
    response = client.post("/classify", json={"message": 123})
    assert response.status_code == 422
    assert response.json()['detail'][0]['type'] == "string_type"

def test_classify_missing_required_field():
    response = client.post("/classify", json={})
    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "missing"

@pytest.mark.parametrize(argnames="message_input, expected_status_code, expected_error_type",
                         argvalues=[
                            ({"message": 123}, 422, "string_type"),
                            ({}, 422, "missing")
                         ],
                         ids=["invalid_message_type", "missing_required_field"])
def test_classify_invalid_type_message(message_input, expected_status_code, expected_error_type):
    response = client.post("/classify", json=message_input)
    assert response.status_code == expected_status_code
    assert response.json()["detail"][0]["type"] == expected_error_type

@pytest.mark.parametrize(argnames="message_input, expected_status_code, expected_error_message",
                         argvalues=[
                            ({"message": ""}, 422, "Please enter a non-empty message!"),
                            ({"message": "   "}, 422, "Please enter a non-empty message!")
                         ],
                         ids=["empty_message", "whitespace_only_message"])
def test_classify_whitespace_only_message(message_input, expected_status_code, expected_error_message):
    response = client.post("/classify", json=message_input)
    assert response.status_code == expected_status_code
    assert response.json()["detail"] == expected_error_message

def test_database_lifespan_creation(tmp_path):
    db_path = tmp_path / "classifications_test.db"
    test_app = create_app(db_path)
    with TestClient(test_app) as client:
        response = client.get('/health')
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
    assert db_path.exists()

def test_classify_normal_message_in_database(tmp_path):
    db_path = tmp_path / "classifications_test.db"
    test_app = create_app(db_path)
    with TestClient(test_app) as client:
        response = client.post('/classify', json={"message": 'I have a payment error'})
        assert response.status_code == 200
        record = fetch_classification_by_id(response.json()["id"], db_path=db_path)
        assert record["message"] == "I have a payment error"
        assert isinstance(response.json()["id"], int)
        assert record["id"] == response.json()["id"]
        assert record["category"] == "Multiple categories"
        assert record["scores"] == {"Technical issue": 1, "Billing issue": 1}
        assert record["matched_keywords"] == {"Technical issue": ["error"],"Billing issue": ["payment"]}

def test_classify_empty_message_in_database(tmp_path):
    db_path = tmp_path / "classifications_test.db"
    test_app = create_app(db_path)
    with TestClient(test_app) as client:
        response = client.post('/classify', json={"message": ""})
        assert response.status_code == 422
        assert response.json()["detail"] == "Please enter a non-empty message!"
        assert len(fetch_classifications(db_path=db_path)) == 0

def test_get_classifications(tmp_path):
    db_path = tmp_path / "classifications_test.db"
    test_app = create_app(db_path)

    with TestClient(test_app) as client:

        # Create two classifications through the POST endpoint.
        record_1 = client.post(
            '/classify',
            json={"message": "I have a payment error"}
        )
        record_2 = client.post(
            '/classify',
            json={"message": "there is a bug in the app"}
        )

        # Retrieve all classifications through the GET endpoint.
        response_classifications = client.get('/classifications')

        assert response_classifications.status_code == 200

        # Verify that the GET endpoint returns exactly two records.
        response_classifications_json = response_classifications.json()
        assert len(response_classifications_json) == 2

        # Build a dictionary using each record's unique ID as its key.
        # This allows us to identify records without relying on their positions in the list.
        records_by_id = {
            record["id"]: record
            for record in response_classifications_json
        }

        # Retrieve the corresponding GET records using the IDs returned by POST.
        record_1_from_get = records_by_id[record_1.json()["id"]]
        record_2_from_get = records_by_id[record_2.json()["id"]]

        # Verify that the first POST response contains the expected classification.
        # We assert against literal expected values because comparing only POST and GET
        # could allow the same incorrect result to pass in both endpoints.
        assert record_1.json()["category"] == "Multiple categories"
        assert record_1.json()["scores"] == {
            "Technical issue": 1,
            "Billing issue": 1
        }
        assert record_1.json()["matched_keywords"] == {
            "Technical issue": ["error"],
            "Billing issue": ["payment"]
        }

        # Independently verify that GET returns the correct classification values.
        # We use the same expected values to verify the GET endpoint's own response.
        assert record_1_from_get["category"] == "Multiple categories"
        assert record_1_from_get["scores"] == {
            "Technical issue": 1,
            "Billing issue": 1
        }
        assert record_1_from_get["matched_keywords"] == {
            "Technical issue": ["error"],
            "Billing issue": ["payment"]
        }

        # Verify the complete persisted record, including fields not returned by POST.
        assert record_1_from_get["message"] == "I have a payment error"
        assert isinstance(record_1_from_get["created_at"], str)
        assert record_1_from_get["created_at"]

        # Independently verify the second POST response against expected values.
        assert record_2.json()["category"] == "Technical issue"
        assert record_2.json()["scores"] == {
            "Technical issue": 1,
            "Billing issue": 0
        }
        assert record_2.json()["matched_keywords"] == {
            "Technical issue": ["bug"],
            "Billing issue": []
        }

        # Independently verify the second GET record against expected values.
        assert record_2_from_get["category"] == "Technical issue"
        assert record_2_from_get["scores"] == {
            "Technical issue": 1,
            "Billing issue": 0
        }
        assert record_2_from_get["matched_keywords"] == {
            "Technical issue": ["bug"],
            "Billing issue": []
        }

        # Verify the remaining persisted fields of the second record.
        assert record_2_from_get["message"] == "there is a bug in the app"
        assert isinstance(record_2_from_get["created_at"], str)
        assert record_2_from_get["created_at"]

def test_get_classifications_from_empty_db(tmp_path):
    db_path = tmp_path / "classifications_test.db"
    test_app = create_app(db_path)

    with TestClient(test_app) as client:
        response_classifications = client.get('/classifications')
        assert response_classifications.status_code == 200
        assert response_classifications.json() == []

def test_get_classification_by_id(tmp_path):
    db_path = tmp_path / "classifications_test.db"
    test_app = create_app(db_path)
    with TestClient(test_app) as client:
        record1 =client.post('/classify',json={"message": "I have a payment error"})
        id1 = record1.json()["id"]
        response_classification_id1 = client.get(f'/classifications/{id1}')
        assert response_classification_id1.status_code == 200
        assert id1 == response_classification_id1.json()["id"]
        assert response_classification_id1.json()["message"] == "I have a payment error"
        assert response_classification_id1.json()["category"] == "Multiple categories"
        assert response_classification_id1.json()["scores"] == {"Technical issue": 1, "Billing issue": 1 }
        assert response_classification_id1.json()["matched_keywords"] == {"Technical issue": ["error"],"Billing issue": ["payment"]}
        assert isinstance(response_classification_id1.json()["created_at"], str)
        assert response_classification_id1.json()["created_at"]

def test_get_not_existing_classification(tmp_path):
    db_path = tmp_path / "classifications_test.db"
    test_app = create_app(db_path)
    with TestClient(test_app) as client:
        response_classifications = client.get('/classifications/1')
        assert response_classifications.status_code == 404
        assert response_classifications.json()["detail"] == "Classification with that ID not found"


