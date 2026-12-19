import re
from dataclasses import dataclass

HINGLISH_MARKERS = {"hai", "hain", "kya", "kaise", "ka", "ki", "ke", "mera", "meri", "mere", "mujhe", "chahiye", "batao", "kahan", "kitna", "kitne", "nahi", "aur", "khata", "shulk", "charges", "milenge"}
TRANSLATIONS = {
    "शुल्क": "fees charges",
    "चार्ज": "charges fees",
    "खाता": "account",
    "बचत": "savings",
    "बचत खाता": "savings account",
    "न्यूनतम": "minimum",
    "बैलेंस": "balance",
    "दस्तावेज़": "documents",
    "दस्तावेज": "documents",
    "खोलने": "open",
    "क्या": "what",
    "कितना": "how much",
    "मासिक": "monthly",
    "नया": "new",
    "पुराना": "legacy old",
    "कृपया": "please",
    "मुझे": "me",
    "बताएं": "tell",
    "शुल्क क्या है": "what is the charge fee",
    "डेमो": "demo sample",
    "अल्फा": "alpha",
    "बीटा": "beta",
}
HINGLISH_EXPANSIONS = {
    "khata": "account",
    "bachat": "savings",
    "shulk": "fees charges",
    "charge": "fees charges",
    "charges": "fees charges",
    "kitna": "how much",
    "kya": "what",
    "kahan": "where",
    "dastavez": "documents",
    "khulne": "open",
    "balance": "balance",
    "minimum": "minimum",
    "mahine": "monthly",
    "mahina": "monthly",
    "demo": "demo sample",
    "alpha": "alpha",
    "beta": "beta",
}

@dataclass
class LanguageResult:
    code: str
    label: str
    normalised_query: str


def detect_language(text: str) -> LanguageResult:
    devanagari = len(re.findall(r"[\u0900-\u097F]", text))
    latin_words = re.findall(r"[a-zA-Z]+", text.lower())
    marker_hits = sum(1 for w in latin_words if w in HINGLISH_MARKERS)
    if devanagari > max(2, len(text) * 0.08):
        code, label = "hi", "Hindi"
    elif marker_hits >= 2:
        code, label = "hinglish", "Hinglish"
    else:
        code, label = "en", "English"
    return LanguageResult(code, label, expand_query(text))


def expand_query(text: str) -> str:
    value = text.lower()
    for phrase, expansion in sorted(TRANSLATIONS.items(), key=lambda item: len(item[0]), reverse=True):
        value = value.replace(phrase, f" {phrase} {expansion} ")
    words = re.findall(r"[a-zA-Z]+|[\u0900-\u097F]+|\d+", value)
    expanded = list(words)
    for word in words:
        if word in HINGLISH_EXPANSIONS:
            expanded.extend(HINGLISH_EXPANSIONS[word].split())
    return " ".join(expanded)


def canonicalise_follow_up(current: str, previous: str | None) -> str:
    if not previous:
        return current
    value = current.lower().strip()
    follow_up_starts = ("and ", "what about", "how about", "also ", "aur ", "iske ", "uska ", "what if", "and for")
    pronouns = ("it", "that", "those", "this", "uska", "iske", "ye", "woh")
    if value.startswith(follow_up_starts) or any(re.search(rf"\b{p}\b", value) for p in pronouns):
        return f"{previous} | follow-up: {current}"
    return current


def decompose_query(text: str) -> list[str]:
    parts = re.split(r"\s+(?:and also|and what about|and how much|also|as well as)\s+|[;?]+", text, flags=re.I)
    cleaned = [p.strip(" ,.") for p in parts if p.strip(" ,.")]
    return cleaned[:4] if len(cleaned) > 1 else [text]
