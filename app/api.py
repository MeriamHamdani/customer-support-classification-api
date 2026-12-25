import sqlite3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.scoring_engine import MessageClassifier
from contextlib import asynccontextmanager
from database import (
    create_table,
    insert_classification,
    fetch_classifications,
    fetch_classification_by_id,
)
import logging

logger = logging.getLogger(__name__)
support_categories = {
        "Technical issue": ["error", "bug", "crash", "failure"],
        "Billing issue": ["payment", "invoice", "refund", "billing"]
    }

class MessageRequest(BaseModel):
    message: str

class ClassificationResponse(BaseModel):
    id: int
    category: str
    scores: dict[str, int]
    matched_keywords: dict[str, list[str]]

class ClassificationRecord(BaseModel):
    id: int
    message: str
    category: str
    scores: dict[str, int]
    matched_keywords: dict[str, list[str]]
    created_at :str


message_classifier = MessageClassifier(support_categories)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup code goes here
    create_table(app.state.db_path)
    yield
    # Shutdown code goes here, if needed


def create_app(db_path="classifications.db"):
    app = FastAPI(lifespan=lifespan) ## Registers the lifespan handler
    app.state.db_path = db_path

    @app.get("/health")
    def health_check():
        return {"status": "ok"}

    @app.post("/classify", response_model=ClassificationResponse)
    def classify(request: MessageRequest):
        try:
            dict_response = message_classifier.classify(request.message)
            last_inserted_row_id= insert_classification(request.message,
                dict_response["category"], dict_response["scores"],
                dict_response["matched_keywords"],
                db_path=app.state.db_path)
            return {
                "id": last_inserted_row_id,
                "category": dict_response["category"],
                "scores": dict_response["scores"],
                "matched_keywords": dict_response["matched_keywords"]
            }
        except ValueError as e:
            raise HTTPException(status_code=422, detail=str(e)) from e
        except sqlite3.Error as e:
            logger.exception("Database error while saving classification")
            raise HTTPException(
                status_code=500,
                detail="An internal server error occurred."
            ) from e

    @app.get("/classifications", response_model=list[ClassificationRecord])
    def get_classifications():
        try:
            records = fetch_classifications(db_path=app.state.db_path)
            return records
        except sqlite3.Error as e:
            logger.exception("Database error while getting the classifications' records")
            raise HTTPException(
                status_code=500,
                detail="An internal server error occurred."
            ) from e

    @app.get("/classifications/{classification_id}", response_model=ClassificationRecord)
    def get_classification_by_id(classification_id: int):
        try:
            classification = fetch_classification_by_id(classification_id, db_path=app.state.db_path)
            if classification is None:
                raise HTTPException(status_code=404, detail="Classification with that ID not found")
            return classification
        except sqlite3.Error as e:
            logger.exception("Database error while getting the classification record with id %s", {classification_id})
            raise HTTPException(
                status_code=500,
                detail="An internal server error occurred."
            ) from e





    return app

app = create_app()



