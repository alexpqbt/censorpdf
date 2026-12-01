import re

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
    found = _name(doc) + _labeled(text) + _schools(text)

    seen = set()
    result = []
    for category, value in found:
        value = value.strip()
        if value and value not in seen:
            seen.add(value)
            result.append((category, value))
    return result
