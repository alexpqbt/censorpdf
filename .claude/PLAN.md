# censorpdf — MVP plan

## Scope
- Input: one text-based English PDF, targeting Philippine resumes.
- Output: censored PDF — text deleted and black box drawn, all images removed, hidden data scrubbed.
- Optional review: `--dry-run` writes a JSON detection list; `--apply` produces the PDF from an edited list.

## Stack
- Python 3.12, managed with uv.
- Runtime: `pymupdf` (use `import pymupdf`, not the deprecated `fitz`), `phonenumbers`.
- Dev: `pytest`. Test fixtures are generated with PyMuPDF.
- CLI: built-in `argparse`.

## Pipeline
1. **Load + check.** Open PDF. If no page has extractable text → exit with "scanned PDFs not supported".
2. **Extract.** Full text per page.
3. **Detect** → list of `(category, text)`:
   - Rules only (no NLP model), targeting Philippine resumes. All patterns in `constants.py`.
   - Name rule: largest-font line on page 1.
   - Labeled-field rule: `Label: value` lines (address, location, birthdate, place of birth, sex, civil status, nationality, height, weight, parents'/spouse's names, …). Value removed, label kept.
   - City rule: capitalized words ending in `City` (e.g. `Quezon City`).
   - Place-sequence rule: `City, Province, Country`, `Province, Country`, `City, Country`, `City, Province`. Anchored on the country (`Philippines|Phils.|PH`) or on a province from `PROVINCES` to avoid matching comma-separated lists. Known false positive: a job title directly before the place on the same line is included (`Software Engineer, Laguna`).
   - School rule: names ending in `University|College|Institute|School|Academy`, with `de`/`del`/`dela`/`de la` particles and `of (the) ...`.
   - Company rule: names ending in `Inc|Corp|Corporation|LLC|Ltd|GmbH|Company|Group`, optional comma.
   - Email and URL (incl. `.ph`) regex rules.
   - Phone: `phonenumbers.PhoneNumberMatcher` with default region `PH` (validated PH mobile/landline; any country with `+`).
   - Not detected: other person names, cities without "City", government IDs (SSS, TIN, PhilHealth, Pag-IBIG, UMID, PhilSys, passport), credit card, bank numbers.
4. **Redact.**
   - For each detected string, `page.search_for(text)` on every page → `add_redact_annot(fill=black)`.
   - Every image box (`page.get_image_rects`) → redaction annotation.
   - `apply_redactions()` on every page.
5. **Clean.** `doc.scrub()` (metadata, XMP, links, JavaScript, embedded files, form fields), then `doc.save(out, garbage=4, deflate=True)`.
6. **Verify.** Reopen output. If `page.search_for` (same matching as step 4) still finds any detected string → exit code 1.

## CLI
```
censorpdf input.pdf -o output.pdf
censorpdf input.pdf --dry-run detections.json
censorpdf input.pdf --apply detections.json -o output.pdf
```
JSON format: list of `{"category": ..., "text": ...}`. No positions stored; recomputed by search.

## Layout
```
src/censorpdf/
  cli.py        # argparse, orchestration
  constants.py  # regex patterns, label categories, provinces, phone region
  detect.py     # name / labeled-field / location / school / company / contact rules
  redact.py     # search, redaction, image removal, scrub, save, verify
tests/
  conftest.py
  make_fixtures.py
  test_detect.py
  test_redact.py
  test_cli.py
```

## Tests
- 3 synthetic resumes generated with PyMuPDF: single-column, two-column, one with a photo.
- Assert known fake PII is absent from output text, no images remain, metadata and links are empty.

## Accepted MVP limitations
- Rule-based detection misses anything without a recognizable pattern or label. Use `--dry-run` + `--apply` to add missed items.
- A detected string split across a line break may not be found by `search_for`; step 6 reports it as a failure.
- Undetected items are not removed, and step 6 cannot catch them.

## Out of scope (deliberately)
Scanned PDFs/OCR, DOCX, non-English, GUI, confidence thresholds, category filters, section detection, multi-column reading order, precision/recall benchmarking.
