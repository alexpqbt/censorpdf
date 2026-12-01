# censorpdf

A command-line tool that censors personal and sensitive information in resume/CV PDFs.

Detection is rule-based (no NLP model) and targets Philippine resumes. It detects and permanently removes:

- **Contact info:** name, email, Philippine mobile and landline numbers (plus `+`-prefixed international numbers), URLs including `.ph` domains, address
- **Demographics:** birthdate, place of birth, age, sex/gender, civil status, nationality, citizenship, religion, height, weight, parents' and spouse's names
- **Locations:** city names written with "City" (e.g., Quezon City, Makati City), and Philippine place sequences ending in a country (`Philippines`/`Phils.`/`PH`) or a province: `City, Province, Country`, `Province, Country`, `City, Country`, `City, Province` (e.g., Tagum, Davao del Norte)
- **Employer and school names:** employers ending in Inc, Corp, Corporation, LLC, Ltd, etc.; schools ending in University, College, etc.
- **All images** (e.g., profile photos)

Government IDs (SSS, TIN, PhilHealth, Pag-IBIG, UMID, PhilSys, passport) are **not** detected; add them with `--dry-run` + `--apply`.

Addresses and demographics are detected only on `Label: value` lines (e.g., `Address: ...`, `Civil Status: ...`); the value is removed and the label is kept.

Redacted text is deleted from the PDF (not just covered) and replaced with a black box. Document metadata, links, and other hidden data are also removed. All processing runs locally; no data leaves the machine.

## Requirements

- [uv](https://docs.astral.sh/uv/) (installs Python 3.12 automatically if missing)
- Text-based PDFs only (scanned PDFs are not supported)
- English-language resumes only

## Installation

```
uv sync
```

This creates `.venv` and installs all dependencies (~235 MB, mostly PyMuPDF and its own dependencies). Runtime dependencies: `pymupdf`, `phonenumbers`.

## Usage

Censor a resume:

```
uv run censorpdf input.pdf -o output.pdf
```

Review detections before censoring:

```
uv run censorpdf input.pdf --dry-run detections.json
```

Edit `detections.json` — delete entries to keep that text, add entries to censor extra text. Only `text` is used for censoring; `category` is informational:

```json
[
  {"category": "EMAIL_ADDRESS", "text": "juan.delacruz@example.com"},
  {"category": "ORGANIZATION", "text": "Acme Corp"}
]
```

Then apply the edited list:

```
uv run censorpdf input.pdf --apply detections.json -o output.pdf
```

Exit codes:

- `0`: success
- `1`: scanned, missing, or unreadable PDF; invalid detections file; or detected text still present in the output
- `2`: invalid command-line arguments

## Development

```
uv run pytest
```

## Limitations

- Detection is rule-based and can miss items or censor too much. Use `--dry-run` to review. Known cases:
  - Missed: names other than the largest-font line, employers without a company suffix (e.g., "Jollibee"), cities without "City" and without a province/country after them, government IDs, URLs with endings other than com/org/net/io/dev/me/co/edu/gov/ph (e.g., `.ai`), phone numbers that are not valid numbers (e.g., typos).
  - Over-censored: a job title written directly before a place on the same line (e.g., `Software Engineer, Laguna` is censored as one location); capitalized words joined by "and" before a school name (e.g., `Python and Riverside University` is censored as one school).
- Every occurrence of a detected text is censored anywhere in the document, case-insensitively.
- Text split across a line break may not be found; the post-redaction check reports this as a failure.
- Always inspect the output before sharing it.

## Author's Comment

Playing around with Claude Code to test what it feels like to have the power of the sun on my hands. This project will be my first test run of the future.

