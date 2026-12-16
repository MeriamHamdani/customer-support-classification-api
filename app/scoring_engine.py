
import re
from typing import  TypedDict
import logging

logger = logging.getLogger(__name__)

class ClassificationResult(TypedDict):
    category: str
    scores: dict[str, int]
    matched_keywords: dict[str, list[str]]

class CalculateScoresResult(TypedDict):
    scores:dict[str, int]
    matched_keywords:dict[str, list[str]]


class MessageClassifier:
    def __init__(self, categories: dict[str, list[str]] ) -> None:

        if not isinstance(categories, dict):
            raise TypeError("[Category-Check] Please enter a category with type dict")
        if not categories:
            raise ValueError("[Category-Check] Please enter a non-empty dict of categories")
        for category, keywords in categories.items():
            if isinstance(category, str) and isinstance(keywords, list):
                if len(keywords) == 0:
                    raise ValueError("[Category-Check] Please enter a non-empty list for keywords in each category")
                for element in keywords:
                    if type(element) is not str:
                        raise TypeError("[Category-Check] Please enter a list of keywords with type str for each category")
                    elif type(element) is str and not element.strip():
                        raise ValueError(
                            "[Category-Check] Please enter a list of str keywords not whitespace-only keywords")

            else:
                raise TypeError("[Category-Check] Please enter a dict with keys str and values list of str")

        self.categories = categories

    def calculate_scores(self, message: str) -> CalculateScoresResult:
        words = extract_keywords(message)
        scores: dict[str, int] = {}
        matched_keywords: dict[str, list[str]] = {}

        for category, keywords in self.categories.items():
            scores[category] = 0
            matched_keywords[category] = []
            for word in words:
                if word in keywords:
                    matched_keywords[category].append(word)
                    scores[category] += 1
        return {
            "scores": scores,
            "matched_keywords": matched_keywords
        }

    def classify(self, message: str) -> ClassificationResult:
        validate_message(message)
        scores_and_keywords = self.calculate_scores(message)
        scores = scores_and_keywords["scores"]
        matched_keywords = scores_and_keywords["matched_keywords"]

        # TODO 4: Find the category with the highest score
        # TODO 5: Handle the case where all scores are zero
        # TODO 6: Handle ties between categories

        matched_categories = [
            category
            for category, score in scores.items()
            if score > 0
        ]
        if len(matched_categories) == 0:
            category = "General question"

        elif len(matched_categories) == 1:
            category = matched_categories[0]

        else:
            category = "Multiple categories"

        logger.info("Message classified successfully. Category: %s", category)

        return {
            "category": category,
            "scores": scores,
            "matched_keywords": matched_keywords
        }


def validate_message(message : str) -> None:
    if not isinstance(message, str):
        raise TypeError("Please enter a message with type str")
    if not message.strip():
        raise ValueError("Please enter a non-empty message!")

def extract_keywords(message : str) -> list[str] :
    validate_message(message)
    words = re.findall(r"\b\w+\b", message.lower())
    return words






