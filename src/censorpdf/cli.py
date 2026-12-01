import argparse
import json
import sys
from collections import Counter

from censorpdf.detect import detect
from censorpdf.redact import load, redact, save, verify


def _parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="censorpdf",
        description="Censor personal and sensitive information in a resume/CV PDF.",
    )
    parser.add_argument("input", help="text-based PDF to censor")
    parser.add_argument("-o", "--output", help="censored PDF to write")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true",
                      help="write detections to a JSON file (-j) instead of censoring")
    mode.add_argument("--apply", metavar="JSON",
                      help="censor the texts listed in JSON instead of detecting them")
    parser.add_argument("-j", "--json", help="detections file to write with --dry-run")
    args = parser.parse_args(argv)

    if args.dry_run and not args.json:
        parser.error("--dry-run requires -j/--json")
    if not args.dry_run and not args.output:
        parser.error("-o/--output is required")
    return args


def _read_detections(path):
    with open(path, encoding="utf-8") as f:
        return [(d["category"], d["text"]) for d in json.load(f)]


def _write_detections(path, detections):
    with open(path, "w", encoding="utf-8") as f:
        json.dump([{"category": c, "text": t} for c, t in detections], f,
                  indent=2, ensure_ascii=False)


def main(argv=None):
    args = _parse_args(argv)

    try:
        doc = load(args.input)
    except (ValueError, RuntimeError) as e:  # PyMuPDF file errors subclass RuntimeError
        print(f"error: {e}", file=sys.stderr)
        return 1

    if args.apply:
        try:
            detections = _read_detections(args.apply)
        except (OSError, ValueError, KeyError, TypeError) as e:
            print(f"error: invalid detections file {args.apply}: {e}", file=sys.stderr)
            return 1
    else:
        detections = detect(doc)

    for category, count in sorted(Counter(c for c, _ in detections).items()):
        print(f"{category}: {count}")

    if args.dry_run:
        _write_detections(args.json, detections)
        print(f"wrote {args.json}")
        return 0

    texts = [text for _, text in detections]
    redact(doc, texts)
    save(doc, args.output)

    remaining = verify(args.output, texts)
    if remaining:
        print(f"error: {len(remaining)} detected item(s) still present in output:", file=sys.stderr)
        for text in remaining:
            print(f"  {text}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
