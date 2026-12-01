import pymupdf
import pytest

from censorpdf.redact import extract_text, load, redact, save, verify
from make_fixtures import PII


def test_load_and_extract(resumes):
    for path in resumes.values():
        doc = load(path)
        pages = extract_text(doc)
        assert len(pages) == 1
        assert all(value in pages[0] for value in PII.values())


def test_load_rejects_image_only_pdf(tmp_path):
    path = tmp_path / "scanned.pdf"
    doc = pymupdf.open()
    page = doc.new_page()
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 10, 10))
    page.insert_image(page.rect, pixmap=pix)
    doc.save(path)

    with pytest.raises(ValueError, match="scanned"):
        load(path)


@pytest.mark.parametrize("layout", ["single_column", "two_column", "photo"])
def test_redact_save_verify(resumes, tmp_path, layout):
    texts = list(PII.values())
    out = tmp_path / "out.pdf"

    doc = load(resumes[layout])
    redact(doc, texts)
    save(doc, out)

    assert verify(out, texts) == []
    with pymupdf.open(out) as result:
        page = result[0]
        assert "Experience" in page.get_text()  # non-PII text is kept
        assert page.get_images() == []
        assert page.get_links() == []
        assert result.metadata["author"] == ""
        assert result.metadata["title"] == ""


def test_verify_reports_remaining_text(resumes):
    assert verify(resumes["single_column"], [PII["email"]]) == [PII["email"]]


def test_verify_matches_like_redact(resumes):
    # search_for ignores case, so a detection differing only in case is still reported.
    upper = PII["email"].upper()
    assert verify(resumes["single_column"], [upper]) == [upper]
