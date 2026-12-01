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

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")

# US-style phone numbers with separators: (212) 555-0147, 212-555-0147, +1 212.555.0147.
PHONE = re.compile(r"(?<!\d)(?:\+\d{1,3}[ .-]?)?(?:\(\d{3}\)|\d{3})[ .-]\d{3}[ .-]\d{4}(?!\d)")

# Web addresses with a common top-level domain. The lookbehind stops matches
# inside an email address (e.g. "example.com" in "jane@example.com").
URL = re.compile(
    r"(?<![@\w.-])(?:https?://)?(?:www\.)?[\w-]+(?:\.[\w-]+)*"
    r"\.(?:com|org|net|io|dev|me|co|edu|gov)\b(?:/[^\s,;)]*)?"
)

CONTACT_PATTERNS = [
    ("EMAIL_ADDRESS", EMAIL),
    ("PHONE_NUMBER", PHONE),
    ("URL", URL),
]

# Capitalized words ending in a company suffix, e.g. "Acme Corporation", "Globex Inc.".
COMPANY = re.compile(
    r"(?:[A-Z][\w&'-]* )+(?:Inc|Corp|Corporation|LLC|Ltd|GmbH|Company|Group)\b\.?"
)
