# Verification report

All four sources compiled successfully using latexmk and pdfLaTeX. The original source/PDF pairs are preserved without alteration. All four source bodies match their originals after canonicalizing the explicitly reviewed LaTeX syntax changes and replacing missing-data plots with their recovered artwork. Titles and author text were not edited; the displayed dates were explicitly frozen to match the supplied PDFs.

| Article | Original pages | Rebuilt pages | Normalized source body | PDF character inventory |
|---|---:|---:|---|---|
| Cobb & Douglas, A Theory of Production (RU) | 32 | 32 | Pass | One additional comma already present in original TeX |
| Douglas, Once Again (EN) | 12 | 12 | Pass | Match |
| Douglas, Once Again (RU) | 16 | 16 | Pass | Match |
| Samuelson, Measurement | 15 | 15 | Pass | Match |

## Known discrepancy (not introduced by the refactor)

The supplied original Cobb–Douglas PDF, page 13, reads `Впрочем имеются основания полагать,` whereas the supplied original TeX reads `Впрочем, имеются основания полагать,`. The source comma was retained exactly as supplied. The regenerated PDF therefore contains one additional comma compared with the supplied PDF. No editorial choice was made to remove it. The strict verifier fails this article rather than concealing the discrepancy; `--allow-known` accepts that single inventory difference explicitly.

## Graphics

Five original plots were cropped as vector PDF assets, with surrounding text removed. At 144 DPI, a pixel-channel comparison against the original PDF crops gave differences of approximately 0.009%, 0.000%, 0.002%, 0.012% and 0.002% respectively (minor rendering/antialiasing differences). All plot labels remain extractable. No data were invented. Original plot sources are retained but cannot be regenerated until the missing data files are recovered.

## Limitations

PDF extraction differs by renderer, ligature mapping, mathematical reading order, float placement and line-end hyphenation. The inventory comparison ignores ASCII hyphens and whitespace; it is not a character-by-character reading-order proof. Some line wraps, float placements and spacing differ, although page counts match. Original layout warnings (overfull boxes, notably tables and long equations) remain, and no blanket claim of perfect visual or textual PDF identity is made. The supplied historical PDFs remain available unchanged. The optional microtype profile is not included in this verification.


## Monochrome edition — 2026-11-27

All five recovered figures were restyled directly in their PDF vector content streams. The archived colored crops are unchanged. The conversion modifies only drawing styles, not path coordinates or text. Original marker shapes and the figure 5 scatter intensity gradient were retained (the latter mapped to a constrained grayscale range); line patterns and marker fill distinguish series without color. All five figures passed exact raw text and vector path-coordinate comparisons.

Compared with the previous refactored edition, all four article `.tex` files are byte-for-byte identical. All 75 rebuilt pages passed exact PyMuPDF raw text extraction comparisons, including glyph positions, text order and font metadata. At 144 DPI, the only changed pixels were within the five chart regions of the Cobb–Douglas article (pages 14, 17, 19, 20 and 23); the other 70 pages were pixel-identical. The original-source regression check also passes with `--allow-known`; the previously documented comma discrepancy is unchanged.

The new `reference/edition-baseline.json` stores source and per-page raw extraction hashes from the previous refactored edition. Run `make verify-edition` for strict regression. This is an extraction-based check using the recorded PyMuPDF version, not a proof across arbitrary PDF viewers. No layout or prose changes were made in this edition.
