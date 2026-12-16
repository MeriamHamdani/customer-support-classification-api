import pytest

from app.scoring_engine import (
    extract_keywords,
    MessageClassifier
)

support_categories = {
            "Technical issue": ["error", "bug", "crash", "failure"],
            "Billing issue": ["payment", "invoice", "refund", "billing"]
        }

hr_categories = {
            "Recruitment": ["interview", "job", "recruitment"],
            "Payroll": ["salary", "payment", "payroll"]
        }
def test_extract_keywords_normal_behavior():
    assert extract_keywords("Hello WORLD") == ["hello", "world"]

def test_extract_keywords_int_input_my_proposition():
    pytest.raises(TypeError, extract_keywords, 123)


def test_extract_keywords_int_input_chatGPT_proposition():
    with pytest.raises(TypeError, match=r"^Please enter a message with type str$"):
        extract_keywords(123)

def test_extract_keywords_empty_input_my_proposition():
    with pytest.raises(ValueError, match=r"^Please enter a non-empty message!$"):
        extract_keywords("")

def test_extract_keywords_only_spaces_input_my_proposition():
    with pytest.raises(ValueError, match=r"^Please enter a non-empty message!$"):
        extract_keywords("   ")


@pytest.mark.parametrize(
    argnames="input_value, expected_exception, expected_exception_message",
    argvalues=[
        (123, TypeError, r"^Please enter a message with type str$"),
        (None, TypeError, r"^Please enter a message with type str$"),
        ("", ValueError, r"^Please enter a non-empty message!$"),
        ("   ", ValueError, r"^Please enter a non-empty message!$"),
    ],
    ids=["integer_input", "none_input", "empty_string", "whitespace_only"],
)
def test_extract_keywords_invalid_input(
                 input_value,
                 expected_exception,
                 expected_exception_message):
    with pytest.raises(expected_exception, match=expected_exception_message):
        extract_keywords(input_value)


@pytest.mark.parametrize(
    argnames="input_message, expected_category, expected_scores, expected_matched_keywords",
    argvalues=[
        ("I have an Error and a Crash", "Technical issue",{'Technical issue': 2, 'Billing issue': 0},
         {"Technical issue": ["error", "crash"], "Billing issue": []} ),
        ("I need a refund", "Billing issue", {'Technical issue': 0, 'Billing issue': 1},
         {"Technical issue": [], "Billing issue": ["refund"]} ),
        ("this application is great", "General question", {'Technical issue': 0, 'Billing issue': 0},
         {"Technical issue": [], "Billing issue": []}         ),
        ("the app crash and need a refund", "Multiple categories", {'Technical issue': 1, 'Billing issue': 1},
         {"Technical issue": [ "crash"], "Billing issue": ["refund"]}         ),
    ],
    ids=["technical_issue", "billing_issue", "general_question", "multiple_categories"])

def test_classify_message(input_message, expected_category, expected_scores, expected_matched_keywords):
    classifier = MessageClassifier(support_categories)
    result = classifier.classify(message=input_message)
    assert result['category'] == expected_category
    assert result['scores'] == expected_scores
    assert result['matched_keywords'] == expected_matched_keywords


@pytest.mark.parametrize(
    argnames="input_message, expected_category, expected_scores, expected_matched_keywords",
    argvalues=[
        ("I need an interview", "Recruitment", {'Recruitment': 1, 'Payroll': 0}, {'Recruitment': ['interview'], 'Payroll': []})
    ],
    ids=["recruitment_question"])

def test_classify_hr_message(input_message, expected_category, expected_scores, expected_matched_keywords):
    hr_classifier= MessageClassifier(hr_categories)
    result = hr_classifier.classify(message=input_message)
    assert result['category'] == expected_category
    assert result['scores'] == expected_scores
    assert result['matched_keywords'] == expected_matched_keywords

def test_classify_support_message():
    support_classifier= MessageClassifier(support_categories)
    result = support_classifier.classify(message="there is an error and a crash")
    assert result['category'] == "Technical issue"
    assert result['scores'] == {'Technical issue': 2, 'Billing issue': 0}
    assert result['matched_keywords'] == {"Technical issue": ["error", "crash" ], "Billing issue": []}

def test_classify_support_and_hr_message():
    support_classifier = MessageClassifier(support_categories)
    hr_classifier = MessageClassifier(hr_categories)
    message = "I need an interview"
    support_result = support_classifier.classify(message)
    hr_result = hr_classifier.classify(message)

    assert support_result['category'] == "General question"
    assert support_result['scores'] == {'Technical issue': 0, 'Billing issue': 0}
    assert support_result['matched_keywords'] == {"Technical issue": [], "Billing issue": []}

    assert hr_result['category'] == "Recruitment"
    assert hr_result['scores'] == {'Recruitment': 1, 'Payroll': 0}
    assert hr_result['matched_keywords'] == {'Recruitment': ['interview'], 'Payroll': []}

@pytest.mark.parametrize(
    argnames= "input_message, expected_exception, expected_exception_message",
    argvalues= [
    (123, TypeError, r"^Please enter a message with type str$"),
    (None, TypeError, r"^Please enter a message with type str$"),
    ("", ValueError, r"^Please enter a non-empty message!$"),
    ("   ", ValueError, r"^Please enter a non-empty message!$"),],
    ids=["integer_input", "none_input", "empty_string", "whitespace_only"]
)
def test_classify_message_invalid_input(input_message, expected_exception, expected_exception_message):
    classifier = MessageClassifier(support_categories)
    with pytest.raises(expected_exception, match=expected_exception_message):
        classifier.classify(message=input_message)


@pytest.mark.parametrize(
    argnames="input_message, expected_scores, expected_matched_keywords",
    argvalues=[
        ('there is a crash and a bug', {'Technical issue': 2, 'Billing issue': 0}, {"Technical issue": ["crash", "bug" ], "Billing issue": []}),
        ('I need a refund for my billing', {'Technical issue': 0, 'Billing issue': 2},{"Technical issue": [], "Billing issue": ["refund", "billing"]} ),
        ('there is a bug in the payment',  {'Technical issue': 1, 'Billing issue': 1}, {"Technical issue": ["bug"], "Billing issue": ["payment"]})
    ], ids=["technical_issue", "billing_issue", "multiple_categories"]
)
def test_calculate_scores(input_message, expected_scores, expected_matched_keywords):
    classifier = MessageClassifier(support_categories)
    result = classifier.calculate_scores(input_message)
    assert result['scores'] == expected_scores
    assert result['matched_keywords'] == expected_matched_keywords

@pytest.mark.parametrize(
    argnames= "input_message, expected_exception, expected_exception_message",
    argvalues= [
    (123, TypeError, r"^Please enter a message with type str$"),
    (None, TypeError, r"^Please enter a message with type str$"),
    ("", ValueError, r"^Please enter a non-empty message!$"),],
    ids=["integer_input", "none_input", "empty_string"]
)
def test_calculate_scores_invalid_input(input_message, expected_exception, expected_exception_message):
    classifier = MessageClassifier(support_categories)
    with pytest.raises(expected_exception, match=expected_exception_message):
        classifier.calculate_scores(input_message)