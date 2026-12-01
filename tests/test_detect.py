import pytest

from censorpdf.detect import detect
from censorpdf.redact import load
from make_fixtures import DETECTED_PII, PII


@pytest.mark.parametrize("layout", ["single_column", "two_column", "photo"])
def test_detects_all_pii(resumes, layout):
    found = {text for _, text in detect(load(resumes[layout]))}
    assert {k: v for k, v in DETECTED_PII.items() if v not in found} == {}


def test_labels_are_kept(resumes):
    found = {text for _, text in detect(load(resumes["single_column"]))}
    assert "Birthdate" not in found
    assert "Civil Status" not in found
    assert "Nationality" not in found


def test_employment_dates_are_kept(resumes):
    found = {text for _, text in detect(load(resumes["single_column"]))}
    assert "2018 - 2023" not in found


@pytest.mark.parametrize(
    "line, expected",
    [
        ("Sex: Female", ("DEMOGRAPHIC", "Female")),
        ("Birthday: May 1, 1995", ("DEMOGRAPHIC", "May 1, 1995")),
        ("Place of Birth: Cebu City", ("LOCATION", "Cebu City")),
        ("Height: 5'4\"", ("DEMOGRAPHIC", "5'4\"")),
        ("Father's Name: Jose Santos", ("PERSON", "Jose Santos")),
        ("Mother’s Name: Ana Santos", ("PERSON", "Ana Santos")),
    ],
)
def test_ph_labels(line, expected):
    from censorpdf.detect import _labeled

    assert _labeled(line) == [expected]


def test_contacts_detected_by_regex(resumes):
    from censorpdf.detect import _contacts
    from censorpdf.redact import extract_text

    text = "\n".join(extract_text(load(resumes["single_column"])))
    assert set(_contacts(text)) == {
        ("EMAIL_ADDRESS", PII["email"]),
        ("PHONE_NUMBER", PII["phone"]),
        ("URL", PII["url"]),
    }


@pytest.mark.parametrize(
    "text",
    ["123-456-789-000", "2018 - 2023", "1105", "juan@example.com", "123456789", "34-1234567-8"],
)
def test_contacts_ignore_non_matches(text):
    from censorpdf.detect import _contacts

    assert [c for c in _contacts(text) if c[0] != "EMAIL_ADDRESS"] == []


@pytest.mark.parametrize(
    "url",
    ["juan.delacruz.com.ph/portfolio", "www.example.edu.ph", "https://example.com"],
)
def test_urls(url):
    from censorpdf.detect import _contacts

    assert _contacts(f"Web: {url}") == [("URL", url)]


def test_company_suffix_rule(resumes):
    found = {text for _, text in detect(load(resumes["single_column"]))}
    assert PII["employer"] in found
    assert {"Python", "SQL", "Docker", "Git"} & found == set()


@pytest.mark.parametrize(
    "line, expected",
    [
        ("Developer, Globex Inc., 2020", "Globex Inc."),
        ("Analyst at Mabuhay Holdings, Inc.", "Mabuhay Holdings, Inc."),
        ("Analyst at Initech LLC", "Initech LLC"),
        ("Built pipelines in Python and SQL.", None),
    ],
)
def test_companies(line, expected):
    from censorpdf.detect import _companies

    found = [text for _, text in _companies(line)]
    assert found == ([expected] if expected else [])


@pytest.mark.parametrize(
    "school",
    [
        "Ateneo de Manila University",
        "Polytechnic University of the Philippines",
        "De La Salle University",
        "University of Santo Tomas",
        "University of Science and Technology",
        "College of William and Mary",
        "Eastern Visayas Agricultural and Technical College",
        "Riverside University",
    ],
)
def test_schools(school):
    from censorpdf.detect import _schools

    assert _schools(f"BSc, {school}, 2018") == [("ORGANIZATION", school)]


@pytest.mark.parametrize(
    "phone",
    [
        "0917 123 4567",
        "09171234567",
        "0917-123-4567",
        "+63 917 123 4567",
        "+639171234567",
        "(02) 8123 4567",
        "02-8123-4567",
        "(032) 123 4567",
        "+63 2 8123 4567",
        "+44 20 7946 0958",
    ],
)
def test_phone_formats(phone):
    from censorpdf.detect import _contacts

    assert _contacts(f"Mobile: {phone}") == [("PHONE_NUMBER", phone)]


@pytest.mark.parametrize(
    "line, expected",
    [
        ("Makati City, 2018 - 2023", ("LOCATION", "Makati City")),
        (
            "Quezon City, Metro Manila, Philippines, 2020",
            ("LOCATION", "Quezon City, Metro Manila, Philippines"),
        ),
        ("Tagum, Davao del Norte, Philippines", ("LOCATION", "Tagum, Davao del Norte, Philippines")),
        ("Cebu City, Cebu, Phils.", ("LOCATION", "Cebu City, Cebu, Phils.")),
        ("Iloilo City, Iloilo, PH", ("LOCATION", "Iloilo City, Iloilo, PH")),
        ("Davao del Norte, Philippines", ("LOCATION", "Davao del Norte, Philippines")),
        ("Tagum, Philippines", ("LOCATION", "Tagum, Philippines")),
        ("Tagum, Davao del Norte, 2019", ("LOCATION", "Tagum, Davao del Norte")),
        ("Quezon City, Metro Manila", ("LOCATION", "Quezon City, Metro Manila")),
        ("Calamba, Laguna", ("LOCATION", "Calamba, Laguna")),
        ("Based in Lapu-Lapu City", ("LOCATION", "Lapu-Lapu City")),
        ("Location: Pasig, Metro Manila", ("LOCATION", "Pasig, Metro Manila")),
        ("City: Baguio", ("LOCATION", "Baguio")),
    ],
)
def test_locations(line, expected):
    from censorpdf.detect import _labeled, _locations

    assert expected in _labeled(line) + _locations(line)


def test_locations_ignore_skills():
    from censorpdf.detect import _locations

    assert _locations("Python, SQL, Docker, Git") == []
    assert _locations("Python, SQL, PHP") == []
    assert _locations("Software Engineer, Acme Corporation") == []
    assert _locations("Rizal Avenue, Unit 5") == []
