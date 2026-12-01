import pytest

from censorpdf.detect import detect
from censorpdf.redact import load
from make_fixtures import PII


@pytest.mark.parametrize("layout", ["single_column", "two_column", "photo"])
def test_detects_all_pii(resumes, layout):
    found = {text for _, text in detect(load(resumes[layout]))}
    assert {k: v for k, v in PII.items() if v not in found} == {}


def test_labels_are_kept(resumes):
    found = {text for _, text in detect(load(resumes["single_column"]))}
    assert "Date of Birth" not in found
    assert "Nationality" not in found


def test_employment_dates_are_kept(resumes):
    found = {text for _, text in detect(load(resumes["single_column"]))}
    assert "2018 - 2023" not in found
