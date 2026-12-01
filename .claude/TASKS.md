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
- [x] `COMPANY` pattern in `constants.py`: capitalized words ending in Inc, Corp, Corporation, LLC, Ltd, GmbH, Company, Group.
- [x] Tests: `Acme Corporation` detected; `Python`, `SQL` not detected.

## 11. Remove Presidio
- [x] Remove `_presidio`, `ENTITIES`, `NLP_CONFIG`.
- [x] `uv remove presidio-analyzer en-core-web-lg`.
- [x] Remove Presidio/spaCy references from README and `PLAN.md`.
- [x] Update tests: fixture SSN is no longer expected to be censored.
- [x] Output check: dry-run diff vs baseline (`reduce-false-positives` task 8) + rendered PDF.
  - 17 → 9 detections per fixture, 0 false positives. Removed: 5 false positives (`SSN`, `Python`, `SQL`, `Docker`, `Git`), 2 redundant address parts, and the real SSN `536-22-1234` (now visible in output).

## 12. Phone formats (`constants.py`)
- [x] Extend `PHONE` to match numbers without separators (`2125550147`, `+12125550147`).
- [x] Extend `PHONE` to match international numbers with a country code and varied grouping (`+44 20 7946 0958`, `+49 30 123456`).
- [x] Tests: new formats detected; `536-22-1234`, `2018 - 2023`, `IL 62704`, 9-digit and 5-digit numbers not detected.
- [x] Output check: dry-run diff vs task 11 + rendered PDF.
  - No change on fixtures (9 → 9); fixtures only contain a US-format phone. New formats covered by unit tests.

## 13. Locations (`constants.py`, `detect.py`)
- [x] `CITY_STATE` pattern: capitalized city words + `, ` + US state abbreviation (`Springfield, IL`, `New York, NY`). Category `LOCATION`.
- [x] Add `Location` and `City` to the `LABELED` rule (category `LOCATION`).
- [x] Fixtures: add a job location (`Seattle, WA`) to the experience section (own line, to fit the two-column layout) and to `PII`.
- [x] Tests: `Seattle, WA` and a `Location: ...` value detected; `Python, SQL` not detected.
- [x] Output check: dry-run diff vs task 12 + rendered PDF.
  - 9 → 11 detections per fixture: `+ Seattle, WA` (job location), `+ Springfield, IL` (part of the address, redundant).
  - Superseded by task 13a: `CITY_STATE` replaced by the Philippine `CITY` rule.

## 13a. Philippine conventions (replaces US-specific rules)
- [x] Phone: replace US formats with PH mobile (`0917 123 4567`, `+63 917 …`) and landline (`(02) 8123 4567`); keep `+` international.
- [x] URL: add `.ph` (e.g. `site.com.ph`).
- [x] Location: replace `US_STATES`/`CITY_STATE` with `CITY` (`Quezon City`, `Makati City`).
- [x] Location: `CITY_PROVINCE_COUNTRY` for `City, Province, Philippines|Phils.|PH`; fixture location changed to `Makati City, Metro Manila, Philippines` (12 → 13 detections).
- [x] Location: generalized to `PLACE_SEQUENCE` (City/Province/Country variations), anchored on country or `PROVINCES` list. Known false positive: job title before the place (`Software Engineer, Laguna` fully matched).
- [x] Labels: add Place of Birth, Birthdate, Birthday, Sex, Civil Status, Height, Weight, Father's/Mother's/Spouse's Name.
- [x] School: allow `de`/`del`/`dela`/`de la` and `of the`.
- [x] Company: allow comma before suffix (`Mabuhay Holdings, Inc.`).
- [x] Government IDs not detected (user decision); fixture TIN expected to remain visible.
- [x] Fixtures switched to Philippine fake data; README and `PLAN.md` updated.
- [x] Output check: 12 detections per fixture; only extra is `Quezon City` (part of the address, redundant); TIN visible.

## 14. School names with "and" (`constants.py`)
- [x] Allow lowercase `and` between capitalized words in `SCHOOL` (e.g. `University of Science and Technology`, `College of William and Mary`).
- [x] Tests: those examples detected in full; `Riverside University` still detected; a line like `Python and Riverside University` → only check and document what is matched.
  - Documented: capitalized words joined by `and` before a school are included. `Python and Riverside University`, `Studied Python and Riverside University`, `BSc Computer Science and Riverside University` are matched in full; `Riverside University and Acme College` is matched as one name.
- [x] Output check: dry-run diff vs task 13.
  - No change on fixtures (13 → 13).

## 15. Phone detection with `phonenumbers`
- [x] `uv add phonenumbers`.
- [x] Replace the `PHONE` regex with `phonenumbers.PhoneNumberMatcher(text, "PH")`; remove `PHONE` from `constants.py` (keep the region `"PH"` as a constant).
- [x] Existing phone tests pass unchanged (PH mobile, PH landline, `+` international; TIN, SSS, years, ZIP not matched).
- [x] Output check: dry-run diff vs task 14.
  - No change (13 → 13).

## 16. Fixtures with PyMuPDF
- [x] Rewrite `tests/make_fixtures.py` with PyMuPDF (`insert_text`, `insert_image` from a `Pixmap`, `set_metadata`, `insert_link`); same layouts, text, metadata, link, photo.
- [x] `uv remove --dev reportlab` (Pillow goes with it).
- [x] All tests pass; rendered fixture looks the same as before.

## 17. `--dry-run FILE`
- [x] `--dry-run` takes the JSON path as its value (like `--apply JSON`); remove `-j/--json` and its manual check.
- [x] Update CLI tests and README usage.

## 18. `verify()` uses `search_for`
- [x] Match with `page.search_for` (same as `redact`) instead of Python `in`.
- [x] Test: a detection that differs only in case from the PDF text is reported if still present.

## 19. Simplify de-duplication in `detect()`
- [x] Replace the `seen` loop with a dict + `setdefault`; behavior unchanged (first category wins, order kept, empty values dropped).
  - Dry-run JSON identical to task 15 (content and order).

## 20. Reuse `extract_text()`
- [x] `detect()` uses `redact.extract_text()` instead of its own page-text join.
  - Dry-run JSON identical to task 15.

## 21. Wrap-up
- [x] README: installation size, detected categories, limitations.
- [x] `PLAN.md`: detection section.
- [x] Full test run.
  - 72 passed; CLI exits 0 on all 3 fixtures.
