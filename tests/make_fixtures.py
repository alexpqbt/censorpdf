"""Generate synthetic resume PDFs with known fake PII for tests.

Run directly to write the PDFs to tests/fixtures/ for manual inspection:
    uv run python tests/make_fixtures.py
"""

import io
from pathlib import Path

from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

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

WIDTH, HEIGHT = A4
MARGIN = 50
LINE = 16


def _draw_lines(c, x, y, lines):
    for line in lines:
        c.drawString(x, y, line)
        y -= LINE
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
    img = Image.new("RGB", (80, 100), (120, 160, 200))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return ImageReader(buf)


def make_resume(path, two_column=False, photo=False):
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setAuthor(PII["name"])
    c.setTitle(f"{PII['name']} - Resume")

    # Name: largest font on page 1.
    c.setFont("Helvetica-Bold", 24)
    c.drawString(MARGIN, HEIGHT - MARGIN - 24, PII["name"])

    if photo:
        c.drawImage(_photo(), WIDTH - MARGIN - 80, HEIGHT - MARGIN - 100, 80, 100)

    c.setFont("Helvetica", 10)
    top = HEIGHT - MARGIN - 60
    if two_column:
        _draw_lines(c, MARGIN, top, _contact_lines())
        _draw_lines(c, WIDTH / 2, top, _body_lines())
    else:
        y = _draw_lines(c, MARGIN, top, _contact_lines())
        _draw_lines(c, MARGIN, y - LINE, _body_lines())

    # Clickable mailto link over the email line.
    c.linkURL(f"mailto:{PII['email']}", (MARGIN, top - 4, MARGIN + 200, top + 10))

    c.showPage()
    c.save()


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
