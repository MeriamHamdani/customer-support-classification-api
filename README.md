# Customer Support Message Classification API

A Python-based REST API that classifies customer support messages into predefined categories using keyword-based scoring.

This project demonstrates Python software engineering, REST API development, database operations, and structured application design.

## Features

- Classifies customer messages into predefined categories.
- Extracts relevant keywords from messages.
- Calculates keyword-based scores for each category.
- Identifies messages matching multiple categories.
- Exposes classification functionality through a REST API.
- Validates incoming requests using Pydantic.
- Persists classification results using SQLite.
- Retrieves all classification records or a specific record by ID.
- Handles application and database errors.
- Includes automated unit and integration tests using pytest.

## Tech Stack

- Python 3.13
- FastAPI
- Pydantic
- SQLite
- Pytest
- Git and GitHub

## Project Structure

```text
customer-support-classification-api/
│
├── app/
│   ├── __init__.py
│   ├── api.py
│   ├── main.py
│   └── scoring_engine.py
│
├── tests/
│   ├── test_api.py
│   ├── test_database.py
│   └── test_scoring_engine.py
│
├── database.py
├── classifications.db
├── requirements.txt
├── README.md
└── .gitignore
```

## Classification Engine

The application currently uses a rule-based classification engine.

Each category has a predefined list of keywords:

| Category | Keywords |
|---|---|
| Technical issue | error, bug, crash, failure |
| Billing issue | payment, invoice, refund, billing |

The classification process consists of:

1. Validating the input message.
2. Extracting keywords from the message.
3. Calculating a score for each category.
4. Identifying matched keywords.
5. Determining the final classification.

Possible classification results:

- Technical issue
- Billing issue
- General question
- Multiple categories

### Example

**Input:**

```text
I have a payment error
```

**Output:**

```json
{
  "category": "Multiple categories",
  "scores": {
    "Technical issue": 1,
    "Billing issue": 1
  },
  "matched_keywords": {
    "Technical issue": ["error"],
    "Billing issue": ["payment"]
  }
}
```

## Database

The application uses SQLite to persist classification records.

The `classifications` table contains the following columns:

| Column | Description |
|---|---|
| id | Unique record identifier |
| message | Original customer message |
| category | Assigned classification |
| scores | Category scores stored as JSON |
| matched_keywords | Matched keywords stored as JSON |
| created_at | Record creation timestamp |

The database operations are implemented separately in `database.py`.

Available database functions:

- `create_table()` – Creates the classifications table if it does not exist.
- `insert_classification()` – Inserts a classification and returns its generated ID.
- `fetch_classifications()` – Retrieves all classification records.
- `fetch_classification_by_id()` – Retrieves a specific classification by ID.

Parameterized SQL queries are used to safely handle user-provided values.

## REST API

The API is implemented using FastAPI.

### Available Endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks API availability |
| POST | `/classify` | Classifies a message and stores the result |
| GET | `/classifications` | Retrieves all stored classifications |
| GET | `/classifications/{classification_id}` | Retrieves a classification by ID |

### 1. Health Check

**Request:**

```http
GET /health
```

**Response:**

```json
{
  "status": "ok"
}
```

### 2. Classify a Message

**Request:**

```http
POST /classify
Content-Type: application/json
```

**Request body:**

```json
{
  "message": "I need help with my refund"
}
```

**Response:**

```json
{
  "id": 1,
  "category": "Billing issue",
  "scores": {
    "Technical issue": 0,
    "Billing issue": 1
  },
  "matched_keywords": {
    "Technical issue": [],
    "Billing issue": ["refund"]
  }
}
```

The classification result is automatically saved in the SQLite database.

### 3. Retrieve All Classifications

**Request:**

```http
GET /classifications
```

Returns a list of all stored classification records, including their IDs, original messages, classification results, and creation timestamps.

If the database contains no records, an empty list is returned.

### 4. Retrieve a Classification by ID

**Request:**

```http
GET /classifications/1
```

Returns the classification record associated with the requested ID.

If the record does not exist, the API returns HTTP 404:

```json
{
  "detail": "Classification with that ID not found"
}
```

## Validation and Error Handling

The application uses different validation and error-handling mechanisms:

- Pydantic validates incoming request data, including required fields and data types.
- The classification engine validates message content and rejects empty or whitespace-only messages.
- FastAPI HTTP exceptions handle application-level errors.

| HTTP Status | Description |
|---|---|
| 200 | Request successfully processed |
| 404 | Classification record not found |
| 422 | Invalid request data or message |
| 500 | Internal database error |

Database errors are logged internally and mapped to a generic HTTP 500 response.

## Installation and Execution

### 1. Clone the Repository

```bash
git clone https://github.com/MeriamHamdani/customer-support-classification-api.git

cd customer-support-classification-api
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it using Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
uvicorn app.api:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### 5. Access Swagger Documentation

FastAPI automatically generates interactive API documentation.

Open the following URL in your browser:

```text
http://127.0.0.1:8000/docs
```

Swagger allows you to execute API requests and inspect their responses directly from the browser.

## Testing

The project uses pytest for automated testing.

Run the complete test suite from the project root:

```bash
python -m pytest -v
```

### Current Test Results

- 50 tests passed.
- Unit tests cover the classification engine and input validation.
- Database tests cover table creation, insertion, and record retrieval.
- API tests cover HTTP endpoints, request validation, error handling, and database integration.

API integration tests use FastAPI's `TestClient` and temporary SQLite databases to isolate test data from the application's default database.

## Future Improvements

- Integrate a Large Language Model (LLM) API for AI-powered classification.
- Explore AI tool calling and agent-based workflows.
- Introduce SQLAlchemy and PostgreSQL for a more scalable database architecture.
- Improve production readiness, configuration management, and deployment.

## Author

**Meriam Hamdani**

GitHub Repository: [customer-support-classification-api](https://github.com/MeriamHamdani/customer-support-classification-api)