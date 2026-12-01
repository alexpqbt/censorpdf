# censorpdf

A command-line tool that censors personal and sensitive information in resume/CV PDFs.

It detects and permanently removes:

- **Contact info:** name, email, phone, address, URLs (LinkedIn, GitHub, portfolio)
- **Government/financial IDs:** SSN, passport, driver's license, credit card, IBAN
- **Demographics:** date of birth, age, nationality, citizenship, marital status, gender, religion, visa status
- **Employer and school names**
- **All images** (e.g., profile photos)

Redacted text is deleted from the PDF (not just covered) and replaced with a black box. Document metadata, links, and other hidden data are also removed. All processing runs locally; no data leaves the machine.

## Requirements

- [uv](https://docs.astral.sh/uv/) (installs Python 3.12 automatically if missing)
- Text-based PDFs only (scanned PDFs are not supported)
- English-language resumes only

## Installation

```
uv sync
```

This creates `.venv` and installs all dependencies, including the spaCy `en_core_web_lg` model (~400 MB download).

## Usage

Censor a resume:

```
uv run censorpdf input.pdf -o output.pdf
```

Review detections before censoring:

```
uv run censorpdf input.pdf --dry-run -j detections.json
```

Edit `detections.json` — delete entries to keep that text, add entries to censor extra text:

```json
[
  {"category": "EMAIL_ADDRESS", "text": "jane.doe@example.com"},
  {"category": "ORGANIZATION", "text": "Acme Corp"}
]
```

Then apply the edited list:

```
uv run censorpdf input.pdf --apply detections.json -o output.pdf
```

## Development

```
uv run pytest
```

The program exits with code 1 if any detected text is still present in the output.

## Limitations

- Detection is automatic and can miss items or censor too much (e.g., technology names tagged as organizations, city names in job entries). Use `--dry-run` to review.
- Text split across a line break may not be found; the post-redaction check reports this as a failure.
- Always inspect the output before sharing it.

## Author's Comment

Playing around with Claude Code to test what it feels like to have the power of the sun on my hands. This is project will be my first test run of the future.

