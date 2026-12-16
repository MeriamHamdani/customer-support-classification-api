# Customer Support Message Classification API

A Python-based REST API that classifies customer support messages into predefined categories using keyword-based scoring.

This project demonstrates Python software engineering, REST API development, automated testing, SQL database operations, and structured application design.

## Features

- Classifies customer messages into predefined categories.
- Calculates keyword-based scores for each category.
- Identifies matched keywords.
- Exposes classification functionality through a REST API.
- Validates incoming requests using Pydantic.
- Persists classification results using SQLite.
- Includes automated tests with pytest.

## Tech Stack

- Python 3.13
- FastAPI
- Pydantic
- SQLite
- SQL
- Pytest

## Project Structure

```text
.
├── app/
│   ├── __init__.py
│   ├── api.py
│   └── scoring_engine.py
├── tests/
│   ├── test_api.py
│   └── test_scoring_engine.py
├── database.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd YOUR_REPOSITORY_NAME
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the API

```bash
uvicorn app.api:app --reload
```

Open the interactive API documentation:

http://127.0.0.1:8000/docs

## Run Tests

```bash
python -m pytest tests -v
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks API availability |
| POST | `/classify` | Classifies a customer message |

### Example Request

```json
{
  "message": "I have a payment error"
}
```

### Example Response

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

## Testing

The project includes automated tests for the classification engine and API endpoints.

Run the complete test suite:

```bash
python -m pytest tests -v
```

## Future Improvements

- Integrate database persistence with the API.
- Introduce SQLAlchemy for database management.
- Support PostgreSQL.
- Integrate Large Language Model APIs.
- Implement AI-powered classification and tool calling.
