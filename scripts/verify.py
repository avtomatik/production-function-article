#!/usr/bin/env python3
"""Conservative source and PDF regression checks against the supplied snapshot."""
from __future__ import annotations

import argparse
import re
import unicodedata
from collections import Counter
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "reference" / "original"
SOURCE = ROOT / "src"


def normalize_body(source: str) -> str:
    """Only the explicitly reviewed syntax changes may disappear here."""
    body = source.split(r"\begin{document}", 1)[1]
    body = re.sub(
        r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}",
        "<PLOT>",
        body,
        flags=re.S,
    )
    body = re.sub(
        r"\\includegraphics\{figures/cobb-douglas-figure-[1-5]\.pdf\}",
        "<PLOT>",
        body,
    )
    for old, new in {
        r"\begin{enumerate}[{(1)}]": r"\begin{enumerate}[label=(\arabic*)]",
        r"\begin{enumerate}[{1)}]": r"\begin{enumerate}[label=\arabic*)]",
        r"\begin{enumerate}[{1.}]": r"\begin{enumerate}[label=\arabic*.]",
        r"\begin{enumerate}[{I.}]": r"\begin{enumerate}[label=\Roman*.]",
        r"\vb{": r"\mathbf{",
        r"\label{eq10-first}": r"\label{eq10}",
        r"\bibitem{Bronfenbrenner:1939-policy}": r"\bibitem{Bronfenbrenner:1}",
    }.items():
        body = body.replace(old, new)
    return re.sub(r"\\frac([0-9])([0-9])", r"\\frac{\1}{\2}", body)


def pdf_content(path: Path) -> tuple[int, str, Counter[str]]:
    blocks = []
    with fitz.open(path) as doc:
        for page in doc:
            for block in page.get_text("blocks"):
                x0, y0, x1, _, text, *_ = block
                # The historical page number is printed at the same position.
                if (
                    text.strip().isdecimal()
                    and 690 < y0 < 700
                    and abs((x0 + x1) / 2 - 305.5) < 4
                ):
                    continue
                blocks.append(text)
        count = len(doc)
    text = unicodedata.normalize("NFKC", "\n".join(blocks))
    # Ignore hyphen glyphs in the inventory because line breaking can introduce
    # them. This deliberately does not establish word order or punctuation parity.
    chars = Counter(ch for ch in text if not ch.isspace() and ch != "-")
    return count, text, chars


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, default=SOURCE)
    parser.add_argument(
        "--allow-known",
        action="store_true",
        help="Accept only the documented original source/PDF comma mismatch.",
    )
    args = parser.parse_args()
    failures = 0
    for original in sorted(REFERENCE.glob("*.tex")):
        name = original.stem
        source_ok = normalize_body(original.read_text()) == normalize_body(
            (SOURCE / original.name).read_text()
        )
        n, _, old = pdf_content(original.with_suffix(".pdf"))
        m, _, new = pdf_content(args.candidate / f"{name}.pdf")
        missing, added = old - new, new - old
        known = (
            name.startswith("cobb_")
            and not missing
            and added == Counter({",": 1})
        )
        passed = (
            source_ok
            and n == m
            and (not missing and not added or (args.allow_known and known))
        )
        print(
            f'{name}: source body={"PASS" if source_ok else "FAIL"}; pages={n}/{m}; missing={dict(missing)}; added={dict(added)}; {"PASS" if passed else "FAIL"}'
        )
        if known:
            print(
                "  Known baseline mismatch: original TeX has a comma after Впрочем, absent from the supplied PDF."
            )
        failures += not passed
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
