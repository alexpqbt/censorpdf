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
