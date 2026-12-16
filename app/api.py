
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.scoring_engine import MessageClassifier

app = FastAPI()

@app.get("/health")
def health_check():
    return {"status": "ok"}

support_categories = {
            "Technical issue": ["error", "bug", "crash", "failure"],
            "Billing issue": ["payment", "invoice", "refund", "billing"]
        }

hr_categories = {
            "Recruitment": ["interview", "job", "recruitment"],
            "Payroll": ["salary", "payment", "payroll"]
        }

class MessageRequest(BaseModel):
    message: str

class ClassificationResponse(BaseModel):
    category: str
    scores: dict[str, int]
    matched_keywords: dict[str, list[str]]

message_classifier = MessageClassifier(support_categories)

@app.post("/classify", response_model=ClassificationResponse)
def classify(request: MessageRequest):
    try:
        return message_classifier.classify(request.message)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e

