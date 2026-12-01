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


def redact(doc, texts):
    """Black out every occurrence of each text and every image, removing the content."""
    for page in doc:
        for text in texts:
            for rect in page.search_for(text):
                page.add_redact_annot(rect, fill=(0, 0, 0))
        for img in page.get_images():
            for rect in page.get_image_rects(img[0]):
                page.add_redact_annot(rect, fill=(0, 0, 0))
        page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE)


def save(doc, path):
    """Remove hidden data (metadata, links, JavaScript, attachments, form fields) and save."""
    doc.scrub()
    doc.save(path, garbage=4, deflate=True)


def verify(path, texts):
    """Return the texts still present in the PDF at path, matched like redact() does."""
    with pymupdf.open(path) as doc:
        return [text for text in texts if any(page.search_for(text) for page in doc)]
