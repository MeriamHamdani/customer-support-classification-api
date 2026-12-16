import logging
from app.scoring_engine import  MessageClassifier

logger = logging.getLogger(__name__)


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )
    try:
        support_categories = {
            "Technical issue": ["error", "bug", "crash", "failure"],
            "Billing issue": ["payment", "invoice", "refund", "billing"]
        }

        hr_categories = {
            "Recruitment": ["interview", "job", "recruitment"],
            "Payroll": ["salary", "payment", "payroll"]
        }

        message_input1 = input("Please Enter your message: ")
        msg_classifier_support = MessageClassifier({"Billing": ["payment"]})
        classification1 = msg_classifier_support.classify(message_input1)
        print(classification1)

        """message_input2 = input("Please Enter your message: ")
        classification2 = msg_classifier_support.classify(message_input2)
        print(classification2)

        message_input3 = input("Please Enter your message: ")
        msg_classifier_hr = MessageClassifier(hr_categories)
        classification3 = msg_classifier_hr.classify(message_input3)
        print(classification3)"""



    except (ValueError, TypeError) as e:
        logger.warning("Invalid input: %s", e)

    except Exception:
        logger.exception("Unexpected error occurred")


if __name__ == "__main__":
    main()
