from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.scoring_engine import MessageClassifier
from contextlib import asynccontextmanager
from database import create_table

support_categories = {
        "Technical issue": ["error", "bug", "crash", "failure"],
        "Billing issue": ["payment", "invoice", "refund", "billing"]
    }

class MessageRequest(BaseModel):
    message: str

class ClassificationResponse(BaseModel):
    category: str
    scores: dict[str, int]
    matched_keywords: dict[str, list[str]]

message_classifier = MessageClassifier(support_categories)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup code goes here
    create_table(app.state.db_path)
    yield

    # Shutdown code goes here, if needed
def create_app(db_path="classifications.db"):
    app = FastAPI(lifespan=lifespan)
    app.state.db_path = db_path

    @app.get("/health")
    def health_check():
        return {"status": "ok"}

    @app.post("/classify", response_model=ClassificationResponse)
    def classify(request: MessageRequest):
        try:
            return message_classifier.classify(request.message)
        except ValueError as e:
            raise HTTPException(status_code=422, detail=str(e)) from e

    return app

app = create_app()



