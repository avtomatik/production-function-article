#!/usr/bin/env python3
"""Restyle the five recovered vector figures without modifying their geometry.
This is intentionally specific to the audited PDF streams in reference/figures-color.
No rasterization, coordinate reconstruction, or text rewriting is performed.
"""
import re
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reference" / "figures-color"
DESTINATION = ROOT / "src" / "figures"
NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)"
RGB = re.compile(rf"(?<!\S)({NUMBER}) ({NUMBER}) ({NUMBER}) (RG|rg)\b")


def style_stream(stream: str, figure: int) -> str:
    # Each coloured curve has one main path and (except figure 4) one legend
    # sample. Markers have their own graphics state, or follow the legend line.
    styles = {"0 0 1": "[]", "1 0 0": "[4 2]", ".45 .3 .15": "[4 1.5 1 1.5]"}
    if figure in (2, 3, 4):
        del styles[".45 .3 .15"]
    if figure == 4:
        del styles["1 0 0"]
    if figure == 5:
        styles = {"1 0 0": "[]", "0 0 1": "[4 2]"}
    for rgb, dash in styles.items():
        # Match a stroked polyline (not a marker path). Reset its styling before
        # any subsequent marker in the same legend graphics state.
        pattern = re.compile(
            rf"(?<!\S){re.escape(rgb)} RG (?:\.3985 w )?({NUMBER} {NUMBER} m (?:{NUMBER} {NUMBER} l )+S)\b"
        )
        stream, count = pattern.subn(
            lambda m: f"0 G .72 w {dash} 0 d {m[1]} [] 0 d .55 w", stream
        )
        expected = 1 if figure == 4 else 2
        if count != expected:
            raise ValueError(
                f"Figure {figure}: expected {expected} curve/legend paths for {rgb}, found {count}"
            )
    if figure != 5:
        for rgb in styles:
            stream = stream.replace(f"{rgb} RG", "0 G")
        for rgb, gray in {
            "0 0 .8": "0",
            ".8 0 0": "1",
            ".6 .4 .2": "1",
        }.items():
            stream = stream.replace(f"{rgb} rg", f"{gray} g")
        # Ensure small open markers retain clear outlines on paper.
        stream = re.sub(r"([01] g 0 G) \.3985 w", r"\1 .55 w", stream)
    else:
        # The original scatter used two different marker shapes and a colour
        # gradient. Map its luminance to a constrained grayscale range;
        # circles have a dark outline, and stars stay dark enough for print.
        def grayscale(match: re.Match[str]) -> str:
            r, g, b = map(float, match.groups()[:3])
            luminance = 0.2126 * r + 0.7152 * g + 0.0722 * b
            if match[4] == "rg":
                return f"{.12 + .70*luminance:.5f} g"
            if abs(b) < 1e-8 and abs(r - 0.8) < 1e-8:
                return "0 G"
            return f"{.08 + .42*luminance:.5f} G"

        stream = RGB.sub(grayscale, stream)
        # Strengthen the fine scatter outlines / star strokes.
        stream = re.sub(r"((?:0|0\.\d+) G) \.3985 w", r"\1 .55 w", stream)
    if RGB.search(stream):
        raise ValueError(f"Figure {figure}: unhandled RGB operator")
    return stream


def main() -> None:
    DESTINATION.mkdir(exist_ok=True)
    for figure in range(1, 6):
        filename = f"cobb-douglas-figure-{figure}.pdf"
        with fitz.open(SOURCE / filename) as doc:
            page = doc[0]
            before_text = page.get_text("rawdict")
            before_paths = [p["items"] for p in page.get_drawings()]
            xrefs = page.get_contents()
            if len(xrefs) != 1 or page.get_xobjects():
                raise ValueError(f"Unexpected stream structure in {filename}")
            xref = xrefs[0]
            stream = doc.xref_stream(xref).decode("latin1")
            doc.update_stream(
                xref, style_stream(stream, figure).encode("latin1")
            )
            doc.save(DESTINATION / filename, garbage=4, deflate=True)
        with fitz.open(DESTINATION / filename) as result:
            if result[0].get_text("rawdict") != before_text:
                raise ValueError(f"{filename}: text changed")
            if [p["items"] for p in result[0].get_drawings()] != before_paths:
                raise ValueError(f"{filename}: path geometry changed")
        print(f"{filename}: exact text and vector-path geometry preserved")


if __name__ == "__main__":
    main()
