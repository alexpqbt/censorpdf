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
    assert "Date of Birth" not in found
    assert "Nationality" not in found


def test_employment_dates_are_kept(resumes):
    found = {text for _, text in detect(load(resumes["single_column"]))}
    assert "2018 - 2023" not in found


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
    ["536-22-1234", "2018 - 2023", "IL 62704", "jane@example.com", "123456789", "62704"],
)
def test_contacts_ignore_non_matches(text):
    from censorpdf.detect import _contacts

    assert [c for c in _contacts(text) if c[0] != "EMAIL_ADDRESS"] == []


def test_company_suffix_rule(resumes):
    found = {text for _, text in detect(load(resumes["single_column"]))}
    assert PII["employer"] in found
    assert {"Python", "SQL", "Docker", "Git"} & found == set()


@pytest.mark.parametrize(
    "line, expected",
    [
        ("Developer, Globex Inc., 2020", "Globex Inc."),
        ("Analyst at Initech LLC", "Initech LLC"),
        ("Built pipelines in Python and SQL.", None),
    ],
)
def test_companies(line, expected):
    from censorpdf.detect import _companies

    found = [text for _, text in _companies(line)]
    assert found == ([expected] if expected else [])


@pytest.mark.parametrize(
    "phone",
    ["2125550147", "+12125550147", "+44 20 7946 0958", "+49 30 123456", "+1 (212) 555-0147"],
)
def test_phone_formats(phone):
    from censorpdf.detect import _contacts

    assert _contacts(f"Phone: {phone}") == [("PHONE_NUMBER", phone)]
