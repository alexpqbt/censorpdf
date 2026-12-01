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
- [x] `load(path)`: open with `pymupdf`; raise an error if no page has extractable text ("scanned PDFs not supported").
- [x] `extract_text(doc)`: list of page texts.
- [x] Test: fixture loads; image-only PDF is rejected.

## 3. Redact + clean + verify (`redact.py`)
Works on a given list of strings, so it can be tested before detection exists.
- [x] `redact(doc, texts)`: `search_for` each string on every page → black redaction annotation.
- [x] Add redaction annotation over every image box (`get_image_rects`).
- [x] `apply_redactions()` on every page.
- [x] `doc.scrub()`, then `save(out, garbage=4, deflate=True)`.
- [x] `verify(out_path, texts)`: return strings still present in output text.
- [x] Tests: hard-coded PII strings absent from output; no images; metadata and links empty.

## 4. Detection (`detect.py`)
- [x] Presidio `AnalyzerEngine` with `en_core_web_lg` and ORGANIZATION enabled; load once.
- [x] Return `(category, text)` for the plan's entity list; deduplicate.
- [x] Name rule: largest-font line on page 1.
- [x] Labeled-field rule (demographics + address): label regex; keep label, return value.
- [x] School rule: regex for names ending in University/College/Institute/School/Academy.
- [x] DATE_TIME not requested from Presidio; DOB comes from the labeled-field rule.
- [x] Tests: each fixture's known PII is detected.

## 5. CLI (`cli.py`)
- [x] Change `pyproject.toml` script to `censorpdf = "censorpdf.cli:main"`; clear `__init__.py` stub.
- [x] `censorpdf input.pdf -o output.pdf`: load → detect → redact → clean → verify; print counts per category; exit 1 on verify failure or scanned PDF.
- [x] Test: end-to-end on each fixture (known PII absent from output).

## 6. Review flow (`cli.py`)
- [x] `--dry-run -j detections.json`: write `[{"category", "text"}]`, no PDF.
- [x] `--apply detections.json -o output.pdf`: skip detection, redact listed strings.
- [x] Test: dry-run → delete one entry → apply → that text remains, others removed.

## 7. Wrap-up
- [x] Run all fixtures manually and inspect outputs visually.
- [x] Update README if behavior differs from it.
- [x] Update `pyproject.toml` description.

---

# Branch `no-presidio`

Goal: see how censorship works without Presidio. Replace only email, phone, URL with regex; detect employers with a company-suffix rule; remove Presidio and the spaCy model. Each task ends with an output check reviewed by the user. Constants go in `src/censorpdf/constants.py`.

Not replaced (no longer detected): person names other than the largest-font line, LOCATION, SSN, credit card, IBAN, passport, driver's license.

## 8. Constants file
- [x] Move `LABELED`, `SCHOOL` from `detect.py` to `constants.py`; tests must still pass.

## 9. Contact regex rules (`detect.py`)
- [x] `EMAIL`, `PHONE`, `URL` patterns in `constants.py`.
- [x] Detector returning `EMAIL_ADDRESS`, `PHONE_NUMBER`, `URL`; URL must not match inside an email.
- [x] Tests: fixture email, phone, URL detected by the regex detector alone.

## 10. Company-suffix rule (`detect.py`)
- [ ] `COMPANY` pattern in `constants.py`: capitalized words ending in Inc, Corp, Corporation, LLC, Ltd, GmbH, Company, Group.
- [ ] Tests: `Acme Corporation` detected; `Python`, `SQL` not detected.

## 11. Remove Presidio
- [x] Remove `_presidio`, `ENTITIES`, `NLP_CONFIG`.
- [x] `uv remove presidio-analyzer en-core-web-lg`.
- [x] Remove Presidio/spaCy references from README and `PLAN.md`.
- [ ] Update tests: fixture SSN is no longer expected to be censored.
- [ ] Output check: dry-run diff vs baseline (`reduce-false-positives` task 8) + rendered PDF.

## 12. Wrap-up
- [ ] README: installation size, detected categories, limitations.
- [ ] `PLAN.md`: detection section.
- [ ] Full test run.
