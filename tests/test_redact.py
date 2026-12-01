import pymupdf
import pytest

from censorpdf.redact import extract_text, load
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
