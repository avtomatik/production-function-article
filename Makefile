LATEXMK ?= latexmk
PYTHON ?= python3

.PHONY: all pdf verify clean
all: pdf

pdf:
	mkdir -p build
	cd src && $(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error -file-line-error -outdir=../build *.tex

verify: pdf
	$(PYTHON) scripts/verify.py --candidate build

clean:
	rm -rf build
