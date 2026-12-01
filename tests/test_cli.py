import pymupdf
import pytest

from censorpdf.cli import main
from make_fixtures import PII


@pytest.mark.parametrize("layout", ["single_column", "two_column", "photo"])
def test_end_to_end(resumes, tmp_path, layout):
    out = tmp_path / "out.pdf"
    assert main([str(resumes[layout]), "-o", str(out)]) == 0

    with pymupdf.open(out) as doc:
        text = doc[0].get_text()
    assert [v for v in PII.values() if v in text] == []


def test_missing_file_returns_error(tmp_path):
    assert main([str(tmp_path / "missing.pdf"), "-o", str(tmp_path / "out.pdf")]) == 1
