import pytest
from fastapi.testclient import TestClient
from app.api import app, create_app
from database import get_classification_by_id, get_classifications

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
        record = get_classification_by_id(response.json()["id"], db_path=db_path)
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
        assert len(get_classifications(db_path=db_path)) == 0
