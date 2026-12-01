"""Generate synthetic resume PDFs with known fake PII for tests.

Run directly to write the PDFs to tests/fixtures/ for manual inspection:
    uv run python tests/make_fixtures.py
"""

from pathlib import Path

import pymupdf

# Known fake PII embedded in every fixture. Tests assert these are removed.
PII = {
    "name": "Juan dela Cruz",
    "email": "juan.delacruz@example.com",
    "phone": "0917 123 4567",
    "url": "linkedin.com/in/juandelacruz",
    "address": "12 Mabini St., Quezon City 1105",
    "tin": "123-456-789-000",
    "dob": "March 14, 1990",
    "civil_status": "Single",
    "nationality": "Filipino",
    "employer": "Acme Corporation",
    "location": "Makati City, Metro Manila, Philippines",
    "school": "Polytechnic University of the Philippines",
}

# PII the detector is expected to find. Government IDs (TIN) are not detected.
DETECTED_PII = {k: v for k, v in PII.items() if k != "tin"}

WIDTH, HEIGHT = pymupdf.paper_size("a4")
MARGIN = 50
LINE = 16


def _draw_lines(page, x, y, lines):
    """Draw lines downward from baseline y (PyMuPDF: y grows downward)."""
    for line in lines:
        page.insert_text((x, y), line, fontname="helv", fontsize=10)
        y += LINE
    return y


def _contact_lines():
    return [
        f"Email: {PII['email']}",
        f"Mobile: {PII['phone']}",
        f"Web: {PII['url']}",
        f"Address: {PII['address']}",
        f"TIN: {PII['tin']}",
        f"Birthdate: {PII['dob']}",
        f"Civil Status: {PII['civil_status']}",
        f"Nationality: {PII['nationality']}",
    ]


def _body_lines():
    return [
        "Experience",
        f"Software Engineer, {PII['employer']}",
        f"{PII['location']}, 2018 - 2023",
        "Built data pipelines in Python and SQL.",
        "",
        "Education",
        "BSc Computer Science, 2014 - 2018",
        PII["school"],
        "",
        "Skills",
        "Python, SQL, Docker, Git",
    ]


def _photo():
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 80, 100))
    pix.set_rect(pix.irect, (120, 160, 200))
    return pix


def make_resume(path, two_column=False, photo=False):
    doc = pymupdf.open()
    page = doc.new_page(width=WIDTH, height=HEIGHT)
    doc.set_metadata({"author": PII["name"], "title": f"{PII['name']} - Resume"})

    # Name: largest font on page 1.
    page.insert_text((MARGIN, MARGIN + 24), PII["name"], fontname="hebo", fontsize=24)

    if photo:
        rect = pymupdf.Rect(WIDTH - MARGIN - 80, MARGIN, WIDTH - MARGIN, MARGIN + 100)
        page.insert_image(rect, pixmap=_photo())

    top = MARGIN + 60
    if two_column:
        _draw_lines(page, MARGIN, top, _contact_lines())
        _draw_lines(page, WIDTH / 2, top, _body_lines())
    else:
        y = _draw_lines(page, MARGIN, top, _contact_lines())
        _draw_lines(page, MARGIN, y + LINE, _body_lines())

    # Clickable mailto link over the email line.
    page.insert_link({
        "kind": pymupdf.LINK_URI,
        "from": pymupdf.Rect(MARGIN, top - 10, MARGIN + 200, top + 4),
        "uri": f"mailto:{PII['email']}",
    })

    doc.save(path)
    doc.close()


def make_all(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "single_column": out_dir / "single_column.pdf",
        "two_column": out_dir / "two_column.pdf",
        "photo": out_dir / "photo.pdf",
    }
    make_resume(paths["single_column"])
    make_resume(paths["two_column"], two_column=True)
    make_resume(paths["photo"], photo=True)
    return paths


if __name__ == "__main__":
    for name, path in make_all(Path(__file__).parent / "fixtures").items():
        print(f"{name}: {path}")
