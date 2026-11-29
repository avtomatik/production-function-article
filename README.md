# Production function articles

LaTeX sources of four articles (including Russian translations), with a deliberately conservative typesetting refactor. The supplied 2021 PDFs and source files are preserved verbatim under `reference/original/`.

## Build

Use a current TeX Live or MiKTeX installation with pdfLaTeX, latexmk, Babel English/Russian, Cyrillic T2A fonts (including CM-Super), AMS math, enumitem, graphicx, indentfirst, multicol, varioref, nccfoots, array, booktabs and multirow. The checked-in PDFs in `src/` were rebuilt with TeX Live 2025/dev (Debian), pdfTeX 1.40.26. From the repository root:

```sh
make pdf
```

Outputs are in `build/`. Alternatively, from `src/`, run `latexmk -pdf -interaction=nonstopmode -halt-on-error ARTICLE.tex`. Run `make clean` to remove local build outputs. Do not delete the figure assets.

## Fidelity policy

- Treat the wording, punctuation, equations, table entries, citations and footnotes as immutable. Do not apply language corrections or normalize spelling.
- Keep the original page counts and displayed 2021 dates. The three A4 PDFs originally used letter-class text dimensions; retain this deliberately for the preservation build.
- `article-common.sty` centralizes shared packages. `article-title-notes.sty` retains the historical unmarked author acknowledgements. The current kernel handles UTF-8 input; `enumitem` replaces `enumerate`; explicit fraction arguments and standard `\mathbf` replace equivalent shorthand. Two duplicate internal Samuelson keys were disambiguated without changing their printed numbers.
- The five Cobb–Douglas graphics are recovered vector artwork from the supplied PDF (pages 14, 17, 19, 20 and 23), because the referenced `.dat` files were absent. Their original editable TikZ expressions remain in `reference/original/`. The assets are exact-source crops rather than reconstructed numeric data; original chart labels, ticks, data coordinates and curves are retained. The current edition uses monochrome vector styling; the unmodified colored crops are archived under `reference/figures-color/`. Figure captions remain native LaTeX.
- The optional `refined` package option enables `microtype` for experimental typography. For example, change `\usepackage[a4output]{article-common}` to `\usepackage[a4output,refined]{article-common}`. This is not the checked-in preservation build; revalidate the PDF before adopting it. Wider margins changes, font migrations, bibliography conversion and large-scale reflow are deferred to avoid risking textual fidelity.

## Monochrome figures

The five figures use black curves, solid/dashed/dash-dot patterns, distinct original marker shapes, and controlled grayscale for the two scatter series in figure 5. The figure dimensions, coordinates, labels and legends are unchanged. No missing numeric data were reconstructed. To reproduce the assets from the archived color crops:

```sh
python3 -m pip install -r requirements-verification.txt
make monochrome
make pdf
```

The converter is deliberately specific to these five recovered vector PDFs and checks exact equality of text extraction and path coordinates. It is not a general PDF recoloring utility. For new plots when the missing datasets are recovered, use explicit black line patterns and marker styles in PGFPlots, rather than its default color cycle.

## Verification

```sh
python3 -m pip install -r requirements-verification.txt
make verify
# To accept the one documented pre-existing baseline discrepancy:
python3 scripts/verify.py --candidate build --allow-known
```

`make verify` is intentionally strict about the detected punctuation discrepancy and currently exits nonzero. The verifier checks exact normalized source-body equality (only reviewed syntactic changes and recovered figure replacements are normalized), page counts, and PDF character inventories excluding whitespace, ASCII hyphens and page-number footers; ligatures are normalized. An inventory cannot independently prove reading order or hyphen/punctuation placement. Source equality is the stronger protection against editorial modifications. For the stricter edition-to-edition check, run `make verify-edition` (the baseline records the PyMuPDF version used). It checks exact article source hashes and per-page raw text extraction including glyph positions and font metadata. See `VERIFICATION.md` for results and limitations. Keep the original PDFs as the canonical historical renderings.

## References for the technical choices

- LaTeX Project: https://www.latex-project.org/help/documentation/
- UTF-8 default (April 2018): https://www.latex-project.org/news/latex2e-news/ltnews28.pdf
- enumitem: https://ctan.org/pkg/enumitem
- microtype: https://ctan.org/pkg/microtype
- latexmk: https://ctan.org/pkg/latexmk
