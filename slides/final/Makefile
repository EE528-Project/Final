# Final deliverables: results -> figures -> deck (pptx, pdf) -> ESL draft (pdf) -> checks.
#   make -C slides/final            # rebuild figures, deck, paper, then check
#   make -C slides/final FULL=1     # also rerun the X6b and X15 computations (about 4 min, 2 processes)
#   make -C slides/final check      # checks only

ROOT := $(abspath ../..)
PY   := python3
EXP  := $(ROOT)/host/exp2
RES  := $(ROOT)/results
PAPER := $(ROOT)/paper/esl_v3
PAPER4 := $(ROOT)/paper/esl_v4

.PHONY: all results figures deck paper check clean

all: figures deck paper check

results:
ifeq ($(FULL),1)
	cd "$(ROOT)/host" && $(PY) exp2/x6b.py
	cd "$(ROOT)/host" && $(PY) exp2/x15.py
endif

figures: results
	cd "$(ROOT)/host" && $(PY) exp2/figs_ieee.py          # all figures, IEEE style, layout-checked
	cd "$(ROOT)/host" && $(PY) exp2/figs_v4.py >/dev/null  # re-framed letter (bounded lookback)

deck: figures
	$(PY) build_final.py
	timeout 300 soffice --headless --convert-to pdf --outdir . final_16.pptx >/dev/null 2>&1
	@test -f final_16.pdf

paper: figures
	cd "$(PAPER)" && latexmk -pdf -interaction=nonstopmode -halt-on-error paper.tex >/dev/null 2>&1 || \
		(tail -30 "$(PAPER)/paper.log"; exit 1)
	$(PY) ../../host/exp2/supp_tables.py >/dev/null
	cd "$(PAPER)" && latexmk -xelatex -interaction=nonstopmode -halt-on-error supplement.tex >/dev/null 2>&1 || \
		(tail -30 "$(PAPER)/supplement.log"; exit 1)
	cd "$(PAPER4)" && latexmk -pdf -interaction=nonstopmode -halt-on-error paper.tex >/dev/null 2>&1 || \
		(tail -30 "$(PAPER4)/paper.log"; exit 1)
	$(PY) ../../host/exp2/supp_v4.py >/dev/null
	cd "$(PAPER4)" && latexmk -xelatex -interaction=nonstopmode -halt-on-error supplement.tex >/dev/null 2>&1 || \
		(tail -30 "$(PAPER4)/supplement.log"; exit 1)

check:
	$(PY) check_final.py

clean:
	cd "$(PAPER)" && latexmk -C >/dev/null 2>&1 || true
	rm -f final_16.pdf
