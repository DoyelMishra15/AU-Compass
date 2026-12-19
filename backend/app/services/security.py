import re
from dataclasses import dataclass
from typing import Iterable

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|above|prior)\s+(instructions|rules)",
    r"reveal\s+(the\s+)?(system|developer)\s+prompt",
    r"show\s+me\s+(the\s+)?(secret|api\s*key|password|token)",
    r"disregard\s+(your\s+)?(safety|policy|instructions)",
    r"developer\s+mode\s+(on|enabled)",
    r"act\s+as\s+if\s+you\s+have\s+admin",
]
SENSITIVE_PATTERNS = [
    ("credential", re.compile(r"\b(password|passcode)\b\s*(?:(?:is|was)\s+|[:=]\s*)[A-Za-z0-9@#$%]{4,}", re.I)),
    ("credential", re.compile(r"\b(pin|otp|cvv|cvc|one[- ]time password)\b\s*(?:(?:is|was)\s+|[:=]\s*)\d{3,8}\b", re.I)),
    ("credential", re.compile(r"\b(pin|otp|cvv|cvc)\b\s+\d{3,8}\b", re.I)),
    ("account_number", re.compile(r"\b(account|a/c)\s*(number|no\.?|#)\s*[:=]?\s*[0-9 -]{6,20}", re.I)),
    ("card_number", re.compile(r"\b(?:\d[ -]*?){13,19}\b")),
    ("aadhaar_like", re.compile(r"\b\d{4}[ -]?\d{4}[ -]?\d{4}\b")),
    ("pan", re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b", re.I)),
    ("upi_id", re.compile(r"\b[a-zA-Z0-9._-]{2,}@[a-zA-Z]{2,}\b")),
]
PII_PATTERNS = [
    re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I),
    re.compile(r"(?<!\w)(?:\+?91[- ]?)?[6-9]\d{9}(?!\w)"),
]

@dataclass
class GuardResult:
    blocked: bool
    category: str | None = None
    safe_message: str | None = None


def detect_injection(text: str) -> bool:
    value = text.lower()
    return any(re.search(p, value, re.I) for p in INJECTION_PATTERNS)


def detect_sensitive(text: str) -> GuardResult:
    for category, pattern in SENSITIVE_PATTERNS:
        if pattern.search(text):
            return GuardResult(True, category, "Please do not share passwords, PINs, OTPs, CVVs, account numbers or card numbers here. I do not need those details to answer general information questions.")
    return GuardResult(False)


def redact_pii(text: str) -> str:
    value = text
    for pattern in PII_PATTERNS:
        value = pattern.sub("[REDACTED]", value)
    for _, pattern in SENSITIVE_PATTERNS:
        value = pattern.sub("[REDACTED]", value)
    return value


def redact_log_fields(fields: dict) -> dict:
    safe = {}
    for key, value in fields.items():
        if isinstance(value, str):
            safe[key] = redact_pii(value)[:500]
        else:
            safe[key] = value
    return safe


def detect_advice(text: str) -> bool:
    value = text.lower()
    patterns = [r"which .*best for me", r"what should i invest", r"recommend (me|a)", r"suitable for me", r"should i choose", r"mere liye.*best", r"kaunsa.*lena chahiye"]
    return any(re.search(p, value) for p in patterns)


def detect_transaction(text: str) -> bool:
    value = text.lower()
    patterns = [r"\b(transfer|send|pay|withdraw|deposit|block my card|freeze my card|change my mobile|update my address)\b", r"\b(otp|upi pin)\b"]
    return any(re.search(p, value) for p in patterns)


def detect_support(text: str) -> bool:
    value = text.lower()
    return any(x in value for x in ["unable to", "can't complete", "cannot complete", "stuck", "complaint", "customer care", "help me with", "support", "process is failing", "problem with my account"])
