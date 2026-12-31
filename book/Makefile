LATEX   = pdflatex
BIBTEX  = bibtex
MAKEIDX = makeindex
MAIN    = main
SOURCES := $(MAIN).tex preamble.sty diagrams.tex \
           $(shell find chapters appendices diagrams -type f -name '*.tex' -print) \
           app_references.bib

.PHONY: all clean

all: $(MAIN).pdf

$(MAIN).pdf: $(SOURCES)
	$(LATEX) $(MAIN)
	$(BIBTEX) $(MAIN)
	$(MAKEIDX) $(MAIN).idx
	$(LATEX) $(MAIN)
	$(LATEX) $(MAIN)

clean:
	rm -f *.aux *.bbl *.blg *.idx *.ilg *.ind *.log *.out *.toc *.lof *.lot \
	      *.loa *.fdb_latexmk *.fls *.synctex.gz
