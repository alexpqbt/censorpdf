import argparse
import sys
from collections import Counter

from censorpdf.detect import detect
from censorpdf.redact import load, redact, save, verify


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="censorpdf",
        description="Censor personal and sensitive information in a resume/CV PDF.",
    )
    parser.add_argument("input", help="text-based PDF to censor")
    parser.add_argument("-o", "--output", required=True, help="censored PDF to write")
    args = parser.parse_args(argv)

    try:
        doc = load(args.input)
    except (ValueError, RuntimeError) as e:  # PyMuPDF file errors subclass RuntimeError
        print(f"error: {e}", file=sys.stderr)
        return 1

    detections = detect(doc)
    texts = [text for _, text in detections]
    redact(doc, texts)
    save(doc, args.output)

    for category, count in sorted(Counter(c for c, _ in detections).items()):
        print(f"{category}: {count}")

    remaining = verify(args.output, texts)
    if remaining:
        print(f"error: {len(remaining)} detected item(s) still present in output:", file=sys.stderr)
        for text in remaining:
            print(f"  {text}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
