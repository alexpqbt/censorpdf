import json

import pymupdf
import pytest

from censorpdf.cli import main
from make_fixtures import DETECTED_PII, PII


@pytest.mark.parametrize("layout", ["single_column", "two_column", "photo"])
def test_end_to_end(resumes, tmp_path, layout):
    out = tmp_path / "out.pdf"
    assert main([str(resumes[layout]), "-o", str(out)]) == 0

    with pymupdf.open(out) as doc:
        text = doc[0].get_text()
    assert [v for v in DETECTED_PII.values() if v in text] == []


def test_missing_file_returns_error(tmp_path):
    assert main([str(tmp_path / "missing.pdf"), "-o", str(tmp_path / "out.pdf")]) == 1


def test_dry_run_then_apply(resumes, tmp_path):
    src = str(resumes["single_column"])
    detections = tmp_path / "detections.json"
    out = tmp_path / "out.pdf"

    assert main([src, "--dry-run", "-j", str(detections)]) == 0
    entries = json.loads(detections.read_text(encoding="utf-8"))
    assert PII["employer"] in [e["text"] for e in entries]

    # User decides to keep the employer name.
    entries = [e for e in entries if e["text"] != PII["employer"]]
    detections.write_text(json.dumps(entries), encoding="utf-8")

    assert main([src, "--apply", str(detections), "-o", str(out)]) == 0
    with pymupdf.open(out) as doc:
        text = doc[0].get_text()
    assert PII["employer"] in text
    assert [k for k, v in DETECTED_PII.items() if k != "employer" and v in text] == []


def test_dry_run_requires_json(resumes):
    with pytest.raises(SystemExit):
        main([str(resumes["single_column"]), "--dry-run"])


def test_apply_rejects_invalid_json(resumes, tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("not json", encoding="utf-8")
    args = [str(resumes["single_column"]), "--apply", str(bad), "-o", str(tmp_path / "out.pdf")]
    assert main(args) == 1
