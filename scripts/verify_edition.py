#!/usr/bin/env python3
"""Strict regression against the previous (2026-11-26) refactored edition.
Raw extraction hashes include text, order, bounding boxes, fonts and positions.
Run with the recorded PyMuPDF version for reproducible extraction.
"""
import argparse
import hashlib
import json
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "reference" / "edition-baseline.json"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def page_digest(page: fitz.Page) -> str:
    return digest(
        json.dumps(
            page.get_text("rawdict"),
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode()
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, default=ROOT / "src")
    args = parser.parse_args()
    baseline = json.loads(MANIFEST.read_text())
    if fitz.VersionBind != baseline["pymupdf"]:
        print(
            f'Warning: baseline used PyMuPDF {baseline["pymupdf"]}; current {fitz.VersionBind}. Extraction can differ between versions.'
        )
    failures = 0
    for name, expected in baseline["articles"].items():
        source_ok = (
            digest((ROOT / "src" / f"{name}.tex").read_bytes())
            == expected["source_sha256"]
        )
        with fitz.open(args.candidate / f"{name}.pdf") as doc:
            actual = [page_digest(page) for page in doc]
        changed = [
            i
            for i, (a, b) in enumerate(zip(actual, expected["pages"]), 1)
            if a != b
        ]
        ok = (
            source_ok and len(actual) == len(expected["pages"]) and not changed
        )
        failures += not ok
        print(
            f'{name}: source={"PASS" if source_ok else "FAIL"}; pages={len(actual)}/{len(expected["pages"])}; changed text/geometry pages={changed}; {"PASS" if ok else "FAIL"}'
        )
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
