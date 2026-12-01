import pymupdf


def load(path):
    """Open a PDF. Raise ValueError if no page has extractable text."""
    doc = pymupdf.open(path)
    if not any(page.get_text().strip() for page in doc):
        doc.close()
        raise ValueError("scanned PDFs not supported")
    return doc


def extract_text(doc):
    """Return the text of each page."""
    return [page.get_text() for page in doc]
