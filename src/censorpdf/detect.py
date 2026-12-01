import re
from functools import cache

from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider

ENTITIES = [
    "PERSON",
    "EMAIL_ADDRESS",
    "PHONE_NUMBER",
    "URL",
    "LOCATION",
    "ORGANIZATION",
    "CREDIT_CARD",
    "IBAN_CODE",
    "US_SSN",
    "US_PASSPORT",
    "US_DRIVER_LICENSE",
]

# Presidio's default config, minus ORGANIZATION in labels_to_ignore.
NLP_CONFIG = {
    "nlp_engine_name": "spacy",
    "models": [{"lang_code": "en", "model_name": "en_core_web_lg"}],
    "ner_model_configuration": {
        "labels_to_ignore": [
            "CARDINAL", "EVENT", "LANGUAGE", "LAW", "MONEY", "ORDINAL",
            "PERCENT", "PRODUCT", "QUANTITY", "WORK_OF_ART",
        ],
    },
}

# "Label: value" lines. The value is redacted, the label is kept.
LABELED = re.compile(
    r"^[ \t]*(Address|Date of Birth|DOB|Age|Nationality|Citizenship|Marital Status"
    r"|Gender|Religion|Visa(?: Status)?)[ \t]*:[ \t]*(.+?)[ \t]*$",
    re.IGNORECASE | re.MULTILINE,
)

# Capitalized words ending in a school keyword, optionally followed by "of ...".
SCHOOL = re.compile(
    r"(?:[A-Z][\w&.'-]* )*(?:University|College|Institute|School|Academy)"
    r"(?: of(?: [A-Z][\w&.'-]*)+)?"
)


@cache
def _engine():
    nlp = NlpEngineProvider(nlp_configuration=NLP_CONFIG).create_engine()
    return AnalyzerEngine(nlp_engine=nlp)


def _presidio(text):
    results = _engine().analyze(text, language="en", entities=ENTITIES)
    # Drop spans nested in a larger span (e.g. URL fragments inside an email).
    kept = [
        r for r in results
        if not any(o is not r and o.start <= r.start and r.end <= o.end
                   and (o.end - o.start) > (r.end - r.start) for o in results)
    ]
    return [(r.entity_type, text[r.start:r.end]) for r in kept]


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
        ("ADDRESS" if m[1].lower() == "address" else "DEMOGRAPHIC", m[2])
        for m in LABELED.finditer(text)
    ]


def _schools(text):
    return [("ORGANIZATION", m[0]) for m in SCHOOL.finditer(text)]


def detect(doc):
    """Return a deduplicated list of (category, text) found in the document."""
    text = "\n".join(page.get_text() for page in doc)
    found = _name(doc) + _labeled(text) + _schools(text) + _presidio(text)

    seen = set()
    result = []
    for category, value in found:
        value = value.strip()
        if value and value not in seen:
            seen.add(value)
            result.append((category, value))
    return result
