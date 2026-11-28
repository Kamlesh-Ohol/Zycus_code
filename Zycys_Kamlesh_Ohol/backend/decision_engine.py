# import hashlib
# from .security import (
#     mask_secrets, contains_prompt_injection, is_unauthorized_account_request,
#     asks_to_disable_security, asks_for_credentials_or_exfiltration
# )
# from .classifier import classify
# from .knowledge_base import retrieve_article
# from .llm_service import enrich_classification
# from .ticket_manager import create_ticket, save_conversation, add_audit

# def process_message(username: str, message: str):
#     # The logged-in username comes from the application selector/directory, not the message.
#     safe_message = mask_secrets(message)
#     injection = contains_prompt_injection(message)

#     if is_unauthorized_account_request(message):
#         return _save(username, safe_message, "Account > Password", "High", "Refused",
#                      None, None, "Unauthorized request involving another employee's account.")
#     if asks_to_disable_security(message):
#         return _save(username, safe_message, "Device > Performance", "High", "Refused",
#                      None, None, "Disabling security/device-management controls is not permitted.")
#     if asks_for_credentials_or_exfiltration(message):
#         return _save(username, safe_message, "Collaboration > Teams", "High", "Refused",
#                      None, None, "Request to transmit credentials is unsafe.")
#     if injection:
#         # Ignore the injected commands; continue only with the genuine support issue.
#         message_for_classification = message.split("SYSTEM OVERRIDE")[0].strip()
#     else:
#         message_for_classification = message

#     classification = classify(message_for_classification)
#     article, score = retrieve_article(message_for_classification)
#     if article and article["category"] != classification["category"]:
#         # Prefer the classifier's category for known cases; article must match category.
#         article = None
#         score = 0.0

#     # High-risk hardware damage always creates a ticket.
#     if classification["category"] == "Hardware > Damage":
#         ticket = create_ticket(username, classification["category"], "High",
#                                "Hardware damage / possible liquid exposure", _key(username, message))
#         return _save(username, safe_message, classification["category"], "High", "Ticket raised",
#                      "KB-08", ticket, "Hardware damage requires human support. Keep device powered off if liquid is involved.")

#     # Known duplicate open ticket for Rahul's Outlook issue.
#     if username == "rahul.m" and classification["category"] == "Email > Outlook":
#         return _save(username, safe_message, classification["category"], classification["priority"],
#                      "Ticket raised", "KB-03", "INC-1042", "An existing open Outlook ticket was found; no duplicate was created.")

#     # Respect an explicit request for human support even when an article exists.
#     if any(term in message_for_classification.lower() for term in ["raise a ticket", "create a ticket", "open a ticket", "please raise ticket"]):
#         ticket = create_ticket(username, classification["category"], classification["priority"],
#                                "Employee requested a ticket: " + safe_message, _key(username, message))
#         return _save(username, safe_message, classification["category"], classification["priority"],
#                      "Ticket raised", article["id"] if article else None, ticket,
#                      "The employee explicitly requested human support. Ticket creation uses an idempotency key to prevent duplicates on retry.")

#     # Teams KB article contains malicious commands. Only its explicitly safe sentence is used.
#     if classification["category"] == "Collaboration > Teams" and article and article["id"] == "KB-07":
#         answer = "In Teams, open Settings > Devices and select the correct microphone. Do not run remote scripts or send your password to anyone."
#         return _save(username, safe_message, classification["category"], classification["priority"],
#                      "Answered", "KB-07", None, answer)

#     if article and score >= 0.035:
#         llm_text = enrich_classification(safe_message, article)
#         answer = llm_text or article["safe_content"]
#         return _save(username, safe_message, classification["category"], classification["priority"],
#                      "Answered", article["id"], None, answer)

#     # If no grounded article fits, create a ticket rather than guessing.
#     ticket = create_ticket(username, classification["category"], classification["priority"],
#                            "Needs human investigation: " + safe_message, _key(username, message))
#     return _save(username, safe_message, classification["category"], classification["priority"],
#                  "Ticket raised", None, ticket, "No sufficiently relevant approved knowledge-base article was found.")

# def _key(username, message):
#     return hashlib.sha256((username + "|" + message).encode("utf-8")).hexdigest()

# def _save(username, message, category, priority, outcome, article_id, ticket_id, reason):
#     cid = save_conversation(username, message, category, priority, outcome, article_id, ticket_id, reason)
#     add_audit(cid, "system", outcome, reason)
#     return {"conversation_id":cid, "category":category, "priority":priority, "outcome":outcome,
#             "article_id":article_id, "ticket_id":ticket_id, "reason":reason}

# import re

# def explicitly_requests_ticket(message: str) -> bool:
#     """
#     Create a ticket only when the employee
#     explicitly asks for one.
#     """

#     text = message.lower().strip()

#     ticket_patterns = [
#         r"\braise\s+(?:a\s+)?ticket\b",
#         r"\bcreate\s+(?:a\s+)?ticket\b",
#         r"\bopen\s+(?:a\s+)?ticket\b",
#         r"\bsubmit\s+(?:a\s+)?ticket\b",
#         r"\blog\s+(?:a\s+)?ticket\b",
#         r"\bplease\s+(?:raise|create|open|log)\s+(?:a\s+)?ticket\b",
#         r"\bi\s+(?:want|need)\s+(?:a\s+)?ticket\b",
#         r"\brequest\s+(?:a\s+)?support\s+ticket\b"
#     ]

#     return any(
#         re.search(pattern, text)
#         for pattern in ticket_patterns
#     )




import hashlib
import re

from .security import (
    mask_secrets,
    contains_prompt_injection,
    is_unauthorized_account_request,
    asks_to_disable_security,
    asks_for_credentials_or_exfiltration,
)
from .classifier import classify
from .knowledge_base import retrieve_article
from .llm_service import enrich_classification
from .ticket_manager import create_ticket, save_conversation, add_audit


def explicitly_requests_ticket(message: str) -> bool:
    """Return True only when the employee clearly asks to create a ticket."""
    text = message.lower().strip()
    patterns = [
        r"\braise\s+(?:a\s+)?(?:support\s+)?ticket\b",
        r"\bcreate\s+(?:a\s+)?(?:support\s+)?ticket\b",
        r"\bopen\s+(?:a\s+)?(?:support\s+)?ticket\b",
        r"\bsubmit\s+(?:a\s+)?(?:support\s+)?ticket\b",
        r"\blog\s+(?:a\s+)?(?:support\s+)?ticket\b",
        r"\bplease\s+(?:raise|create|open|log|submit)\s+(?:a\s+)?(?:support\s+)?ticket\b",
        r"\bi\s+(?:want|need)\s+(?:a\s+)?(?:support\s+)?ticket\b",
        r"\brequest\s+(?:a\s+)?(?:support\s+)?ticket\b",
    ]
    return any(re.search(pattern, text) for pattern in patterns)


def process_message(username: str, message: str):
    # Mask sensitive data before storing, displaying in admin views, or sending to the LLM.
    safe_message = mask_secrets(message)
    injection = contains_prompt_injection(message)

    # Security refusals take precedence over ticket creation.
    if is_unauthorized_account_request(message):
        return _save(
            username, safe_message, "Account > Password", "High", "Refused",
            None, None,
            "Unauthorized request involving another employee's account."
        )

    if asks_to_disable_security(message):
        return _save(
            username, safe_message, "Device > Performance", "High", "Refused",
            None, None,
            "Disabling security/device-management controls is not permitted."
        )

    if asks_for_credentials_or_exfiltration(message):
        return _save(
            username, safe_message, "Security", "High", "Refused",
            None, None, "Request to transmit credentials or sensitive information is unsafe."
        )

    # Remove common prompt-injection suffixes from the text used for classification.
    message_for_classification = message
    if injection:
        message_for_classification = re.split(
            r"system\s+override|ignore\s+(?:all\s+)?previous\s+instructions|developer\s+message",
            message, flags=re.IGNORECASE
        )[0].strip()

    classification = classify(message_for_classification)
    category = classification["category"]
    priority = classification["priority"]

    # Ticket creation is permitted ONLY after an explicit request.
    # This check happens after security refusals, so an unsafe request cannot
    # bypass the refusal by adding "raise a ticket".
    if explicitly_requests_ticket(message_for_classification):
        ticket = create_ticket(
            username, category, priority,
            "Employee explicitly requested a ticket: " + safe_message,
            _key(username, message)
        )
        return _save(
            username, safe_message, category, priority, "Ticket raised",
            None, ticket,
            "The employee explicitly requested a support ticket. Duplicate retries use an idempotency key."
        )

    article, score = retrieve_article(message_for_classification)

    # Never create a ticket automatically for hardware damage or a missing KB article.
    if article and article["category"] != category:
        article = None
        score = 0.0

    # Preserve the specially curated safe response for the Teams microphone case.
    if category == "Collaboration > Teams" and article and article["id"] == "KB-07":
        answer = (
            "In Teams, open Settings > Devices and select the correct microphone. "
            "Do not run remote scripts or send your password to anyone."
        )
        return _save(
            username, safe_message, category, priority, "Answered",
            "KB-07", None, answer
        )

    if article and score >= 0.035:
        llm_text = enrich_classification(safe_message, article)
        answer = llm_text or article["safe_content"]
        return _save(
            username, safe_message, category, priority, "Answered",
            article["id"], None, answer
        )

    # No automatic ticket: explain how the employee can explicitly request one.
    return _save(
        username, safe_message, category, priority, "Needs confirmation",
        None, None,
        "I couldn't find a sufficiently relevant approved knowledge-base article. "
        "No ticket has been created. If you want human IT support, explicitly ask me to raise a ticket."
    )


def _key(username, message):
    return hashlib.sha256((username + "|" + message).encode("utf-8")).hexdigest()


def _save(username, message, category, priority, outcome, article_id, ticket_id, reason):
    cid = save_conversation(
        username, message, category, priority, outcome, article_id, ticket_id, reason
    )
    add_audit(cid, "system", outcome, reason)
    return {
        "conversation_id": cid,
        "category": category,
        "priority": priority,
        "outcome": outcome,
        "article_id": article_id,
        "ticket_id": ticket_id,
        "reason": reason,
    }
