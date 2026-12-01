import re

# "Label: value" lines. The value is redacted, the label is kept.
LABELED = re.compile(
    r"^[ \t]*(Address|Location|City|Place of Birth|Date of Birth|Birthdate|Birthday|DOB"
    r"|Age|Sex|Gender|Civil Status|Marital Status|Nationality|Citizenship|Religion"
    r"|Height|Weight|Father['’]s Name|Mother['’]s Name|Spouse(?:['’]s Name)?"
    r"|Visa(?: Status)?)[ \t]*:[ \t]*(.+?)[ \t]*$",
    re.IGNORECASE | re.MULTILINE,
)

# Category per LABELED label (lowercase, straight apostrophe). Labels not listed are DEMOGRAPHIC.
LABEL_CATEGORIES = {
    "address": "ADDRESS",
    "location": "LOCATION",
    "city": "LOCATION",
    "place of birth": "LOCATION",
    "father's name": "PERSON",
    "mother's name": "PERSON",
    "spouse": "PERSON",
    "spouse's name": "PERSON",
}

# Philippine city names, which are usually written with "City",
# e.g. "Quezon City", "Makati City", "Lapu-Lapu City".
CITY = re.compile(r"\b(?:[A-Z][\w-]* ){1,2}City\b")

# Capitalized place name; lowercase "del"/"de"/"de la" allowed inside (e.g. "Davao del Norte").
_PLACE = r"[A-Z][\w-]*(?: (?:del |de la |de )?[A-Z][\w-]*)*"

_COUNTRY = r"(?:Philippines\b|Phils?\.|PH\b)"

PROVINCES = (
    "Metro Manila", "NCR",
    "Abra", "Agusan del Norte", "Agusan del Sur", "Aklan", "Albay", "Antique", "Apayao",
    "Aurora", "Basilan", "Bataan", "Batanes", "Batangas", "Benguet", "Biliran", "Bohol",
    "Bukidnon", "Bulacan", "Cagayan", "Camarines Norte", "Camarines Sur", "Camiguin",
    "Capiz", "Catanduanes", "Cavite", "Cebu", "Cotabato", "Davao de Oro",
    "Davao del Norte", "Davao del Sur", "Davao Occidental", "Davao Oriental",
    "Dinagat Islands", "Eastern Samar", "Guimaras", "Ifugao", "Ilocos Norte",
    "Ilocos Sur", "Iloilo", "Isabela", "Kalinga", "La Union", "Laguna",
    "Lanao del Norte", "Lanao del Sur", "Leyte", "Maguindanao del Norte",
    "Maguindanao del Sur", "Marinduque", "Masbate", "Misamis Occidental",
    "Misamis Oriental", "Mountain Province", "Negros Occidental", "Negros Oriental",
    "Northern Samar", "Nueva Ecija", "Nueva Vizcaya", "Occidental Mindoro",
    "Oriental Mindoro", "Palawan", "Pampanga", "Pangasinan", "Quezon", "Quirino",
    "Rizal", "Romblon", "Samar", "Sarangani", "Siquijor", "Sorsogon", "South Cotabato",
    "Southern Leyte", "Sultan Kudarat", "Sulu", "Surigao del Norte", "Surigao del Sur",
    "Tarlac", "Tawi-Tawi", "Zambales", "Zamboanga del Norte", "Zamboanga del Sur",
    "Zamboanga Sibugay",
)
_PROVINCE = "|".join(sorted(PROVINCES, key=len, reverse=True))

# Philippine place sequences, anchored on the country or on a known province so
# comma-separated lists like "Python, SQL, Docker" are not matched:
#   City, Province, Country   Quezon City, Metro Manila, Philippines
#   Province, Country         Davao del Norte, Philippines
#   City, Country             Tagum, Phils.
#   City, Province            Tagum, Davao del Norte
PLACE_SEQUENCE = re.compile(
    rf"\b{_PLACE}(?:, {_PLACE})?, {_COUNTRY}"
    rf"|\b{_PLACE}, (?:{_PROVINCE})\b"
)

LOCATION_PATTERNS = [PLACE_SEQUENCE, CITY]

# Capitalized words ending in a school keyword, optionally followed by "of ..." / "of the ...".
# Lowercase "and" and Spanish particles are allowed between words, e.g.
# "Ateneo de Manila University", "University of Science and Technology".
SCHOOL = re.compile(
    r"(?:[A-Z][\w&.'-]* (?:(?:de la|de|del|dela|and) )?)*"
    r"(?:University|College|Institute|School|Academy)"
    r"(?: of(?: the)?(?: (?:and )?[A-Z][\w&.'-]*)+)?"
)

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")

# Phone numbers, one alternative per format (separators optional unless shown):
#   PH mobile:     0917 123 4567, 09171234567, +63 917 123 4567, +639171234567
#   PH landline:   (02) 8123 4567, 02-8123-4567, (032) 123 4567, +63 2 8123 4567
#   international: +44 20 7946 0958, +49 30 123456 (requires "+")
PHONE = re.compile(
    r"(?<!\d)(?:"
    r"(?:\+63[ .-]?|0)9\d{2}[ .-]?\d{3}[ .-]?\d{4}"
    r"|(?:\+63[ .-]?\d{1,2}|\(0\d{1,2}\)|0\d{1,2})[ .-]?\d{3,4}[ .-]?\d{4}"
    r"|\+\d{1,3}(?:[ .-]\d{1,6}){2,4}"
    r")(?!\d)"
)

# Web addresses with a common top-level domain, including Philippine ".ph"
# (e.g. "site.com.ph"). The lookbehind stops matches inside an email address
# (e.g. "example.com" in "juan@example.com").
URL = re.compile(
    r"(?<![@\w.-])(?:https?://)?(?:www\.)?[\w-]+(?:\.[\w-]+)*"
    r"\.(?:com|org|net|io|dev|me|co|edu|gov|ph)\b(?:/[^\s,;)]*)?"
)

CONTACT_PATTERNS = [
    ("EMAIL_ADDRESS", EMAIL),
    ("PHONE_NUMBER", PHONE),
    ("URL", URL),
]

# Capitalized words ending in a company suffix, with an optional comma before it,
# e.g. "Acme Corporation", "Mabuhay Holdings, Inc.".
COMPANY = re.compile(
    r"(?:[A-Z][\w&'-]* )*[A-Z][\w&'-]*,? (?:Inc|Corp|Corporation|LLC|Ltd|GmbH|Company|Group)\b\.?"
)
