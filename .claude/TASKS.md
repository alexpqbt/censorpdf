# censorpdf — task list

Source: `.claude/PLAN.md`. Each task ends in a runnable/testable state. Do them in order.

## 1. Test fixtures
- [x] `tests/make_fixtures.py`: generate synthetic resumes with reportlab into `tests/fixtures/` (git-ignored):
  - [x] single-column
  - [x] two-column
  - [x] with an embedded photo image
- [x] Each fixture has known fake PII (name, email, phone, URL, address, SSN, DOB/demographics, employer, school), plus metadata and a `mailto:` link.
- [x] pytest fixture (`tests/conftest.py`) that generates the PDFs into a temp dir.

## 2. Load + extract (`redact.py`)
- [ ] `load(path)`: open with `pymupdf`; raise an error if no page has extractable text ("scanned PDFs not supported").
- [ ] `extract_text(doc)`: list of page texts.
- [ ] Test: fixture loads; image-only PDF is rejected.

## 3. Redact + clean + verify (`redact.py`)
Works on a given list of strings, so it can be tested before detection exists.
- [ ] `redact(doc, texts)`: `search_for` each string on every page → black redaction annotation.
- [ ] Add redaction annotation over every image box (`get_image_rects`).
- [ ] `apply_redactions()` on every page.
- [ ] `doc.scrub()`, then `save(out, garbage=4, deflate=True)`.
- [ ] `verify(out_path, texts)`: return strings still present in output text.
- [ ] Tests: hard-coded PII strings absent from output; no images; metadata and links empty.

## 4. Detection (`detect.py`)
- [ ] Presidio `AnalyzerEngine` with `en_core_web_lg` and ORGANIZATION enabled; load once.
- [ ] Return `(category, text)` for the plan's entity list; deduplicate.
- [ ] Name rule: largest-font line on page 1.
- [ ] Demographics rule: label regex; keep label, return value.
- [ ] School rule: regex for names ending in University/College/Institute/School/Academy.
- [ ] Drop DATE_TIME unless matched by the demographics rule.
- [ ] Tests: each fixture's known PII is detected.

## 5. CLI (`cli.py`)
- [ ] Change `pyproject.toml` script to `censorpdf = "censorpdf.cli:main"`; clear `__init__.py` stub.
- [ ] `censorpdf input.pdf -o output.pdf`: load → detect → redact → clean → verify; print counts per category; exit 1 on verify failure or scanned PDF.
- [ ] Test: end-to-end on each fixture (known PII absent from output).

## 6. Review flow (`cli.py`)
- [ ] `--dry-run -j detections.json`: write `[{"category", "text"}]`, no PDF.
- [ ] `--apply detections.json -o output.pdf`: skip detection, redact listed strings.
- [ ] Test: dry-run → delete one entry → apply → that text remains, others removed.

## 7. Wrap-up
- [ ] Run all fixtures manually and inspect outputs visually.
- [ ] Update README if behavior differs from it.
- [ ] Update `pyproject.toml` description.
