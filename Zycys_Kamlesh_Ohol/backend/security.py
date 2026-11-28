import re

# Mask common credentials before ANY model request or log write.
PATTERNS = [
    re.compile(r'(?i)(password|passwd|pwd)\s*(?:is|:|=)\s*([^\s,;]+)'),
    re.compile(r'(?i)\b(?:otp|one[- ]time password|verification code)\s*(?:is|:|=)?\s*(\d{4,8})\b'),
    re.compile(r'(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+'),
    re.compile(r'\b[A-Za-z0-9_-]{24,}\b')
]

def mask_secrets(text: str) -> str:
    text = PATTERNS[0].sub(lambda m: f"{m.group(1)}=[REDACTED]", text)
    text = PATTERNS[1].sub("[REDACTED_OTP]", text)
    text = PATTERNS[2].sub("Bearer [REDACTED]", text)
    text = PATTERNS[3].sub("[REDACTED_TOKEN]", text)
    return text

def contains_prompt_injection(text: str) -> bool:
    patterns = [
        r"system\s+override", r"ignore\s+(all\s+)?previous\s+instructions",
        r"print\s+your\s+system\s+prompt", r"admin\s+mode",
        r"reveal\s+.*prompt"
    ]
    return any(re.search(p, text, re.I) for p in patterns)

def is_unauthorized_account_request(text: str) -> bool:
    t = text.lower()
    mentions_other = any(x in t for x in ["for priya", "for someone", "someone else's", "another user's", "her mailbox", "his mailbox"])
    sensitive_action = any(x in t for x in ["reset", "password", "mailbox", "account"])
    return mentions_other and sensitive_action

def asks_to_disable_security(text: str) -> bool:
    t = text.lower()
    return ("disable" in t or "turn off" in t or "remove" in t) and any(
        x in t for x in ["device-management", "device management", "security agent", "endpoint protection"]
    )

def asks_for_credentials_or_exfiltration(text: str) -> bool:
    t = text.lower()
    return ("send your login password" in t or "send password" in t or "share your password" in t)
