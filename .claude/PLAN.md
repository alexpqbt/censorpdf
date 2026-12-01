# censorpdf — MVP plan

## Scope
- Input: one text-based English PDF.
- Output: censored PDF — text deleted and black box drawn, all images removed, hidden data scrubbed.
- Optional review: `--dry-run` writes a JSON detection list; `--apply` produces the PDF from an edited list.

## Stack
- Python 3.12, managed with uv.
- Runtime: `pymupdf` (use `import pymupdf`, not the deprecated `fitz`), `presidio-analyzer`, spaCy `en_core_web_lg` 3.8.0 (direct-URL dependency in `pyproject.toml`).
- Dev: `pytest`, `reportlab` (test fixtures only).
- CLI: built-in `argparse`.

## Pipeline
1. **Load + check.** Open PDF. If no page has extractable text → exit with "scanned PDFs not supported".
2. **Extract.** Full text per page.
3. **Detect** → list of `(category, text)`:
   - Presidio with ORGANIZATION enabled (ignored by default config): PERSON, EMAIL_ADDRESS, PHONE_NUMBER, URL, LOCATION, ORGANIZATION, CREDIT_CARD, IBAN_CODE, US_SSN, US_PASSPORT, US_DRIVER_LICENSE. Spans nested inside a larger span are dropped.
   - Name rule: largest-font line on page 1 (catches all-caps names spaCy misses).
   - Labeled-field rule: regex `(Address|Date of Birth|DOB|Age|Nationality|Citizenship|Marital Status|Gender|Religion|Visa)\s*:` captures the rest of the line. Value removed, label kept. `Address` is included because Presidio has no street-address recognizer.
   - School rule: regex for names ending in `University|College|Institute|School|Academy`.
   - DATE_TIME is not requested from Presidio (it would remove employment dates); date of birth comes from the labeled-field rule.
4. **Redact.**
   - For each detected string, `page.search_for(text)` on every page → `add_redact_annot(fill=black)`.
   - Every image box (`page.get_image_rects`) → redaction annotation.
   - `apply_redactions()` on every page.
5. **Clean.** `doc.scrub()` (metadata, XMP, links, JavaScript, embedded files, form fields), then `doc.save(out, garbage=4, deflate=True)`.
6. **Verify.** Reopen output. If any detected string is still found in its text → exit code 1.

## CLI
```
censorpdf input.pdf -o output.pdf
censorpdf input.pdf --dry-run -j detections.json
censorpdf input.pdf --apply detections.json -o output.pdf
```
JSON format: list of `{"category": ..., "text": ...}`. No positions stored; recomputed by search.

## Layout
```
src/censorpdf/
  cli.py        # argparse, orchestration
  detect.py     # Presidio setup, name / demographics / school rules
  redact.py     # search, redaction, image removal, scrub, save, verify
tests/
  make_fixtures.py
  test_detect.py
  test_redact.py
  test_cli.py
```

## Tests
- 2–3 synthetic resumes generated with reportlab: single-column, two-column, one with a photo.
- Assert known fake PII is absent from output text, no images remain, metadata and links are empty.

## Accepted MVP limitations
- spaCy may tag technology names ("AWS", "Salesforce") as ORG → redacted. Use `--dry-run`.
- LOCATION also removes city names in job entries.
- A detected string split across a line break may not be found by `search_for`; step 6 reports it as a failure.
- Undetected items are not removed, and step 6 cannot catch them.

## Out of scope (deliberately)
Scanned PDFs/OCR, DOCX, non-English, GUI, confidence thresholds, category filters, section detection, multi-column reading order, precision/recall benchmarking.
