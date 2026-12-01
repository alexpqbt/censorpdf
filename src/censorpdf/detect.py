import phonenumbers

from censorpdf.constants import (
    COMPANY,
    CONTACT_PATTERNS,
    LABEL_CATEGORIES,
    LABELED,
    LOCATION_PATTERNS,
    PHONE_REGION,
    SCHOOL,
)
from censorpdf.redact import extract_text


def _name(doc):
    """Text of the largest-font spans on page 1."""
    spans = [
        span
        for block in doc[0].get_text("dict")["blocks"]
        for line in block.get("lines", [])
        for span in line["spans"]
        if span["text"].strip()
    ]
    if not spans:
        return []
    size = max(s["size"] for s in spans)
    return [("PERSON", s["text"].strip()) for s in spans if s["size"] == size]


def _labeled(text):
    return [
        (LABEL_CATEGORIES.get(m[1].lower().replace("’", "'"), "DEMOGRAPHIC"), m[2])
        for m in LABELED.finditer(text)
    ]


def _locations(text):
    return [
        ("LOCATION", m[0])
        for pattern in LOCATION_PATTERNS
        for m in pattern.finditer(text)
    ]


def _schools(text):
    return [("ORGANIZATION", m[0]) for m in SCHOOL.finditer(text)]


def _companies(text):
    return [("ORGANIZATION", m[0]) for m in COMPANY.finditer(text)]


def _phones(text):
    return [
        ("PHONE_NUMBER", m.raw_string)
        for m in phonenumbers.PhoneNumberMatcher(text, PHONE_REGION)
    ]


def _contacts(text):
    found = [
        (category, m[0].rstrip("."))
        for category, pattern in CONTACT_PATTERNS
        for m in pattern.finditer(text)
    ]
    return found + _phones(text)


def detect(doc):
    """Return a deduplicated list of (category, text) found in the document."""
    text = "\n".join(extract_text(doc))
    found = (
        _name(doc) + _labeled(text) + _locations(text)
        + _schools(text) + _companies(text) + _contacts(text)
    )

    # Deduplicate by text: first category wins, order is kept.
    unique = {}
    for category, value in found:
        unique.setdefault(value.strip(), category)
    return [(category, value) for value, category in unique.items() if value]
