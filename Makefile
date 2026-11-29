LATEXMK ?= latexmk
PYTHON ?= python3

.PHONY: all pdf verify verify-edition monochrome clean
all: pdf

pdf:
	mkdir -p build
	cd src && $(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error -file-line-error -outdir=../build *.tex

verify: pdf
	$(PYTHON) scripts/verify.py --candidate build

verify-edition: pdf
	$(PYTHON) scripts/verify_edition.py --candidate build

monochrome:
	$(PYTHON) scripts/monochrome_figures.py

clean:
	rm -rf build
