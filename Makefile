# marja - common tasks. Every target is a plain python command, so they also work on Windows
# without make (copy the command).
PY ?= python

.PHONY: help eval figures gif test lint all

help:
	@echo "eval figures gif test lint"

eval:               ## the 13-query eval set, Arabic-aware vs. naive, over the real SQU PDF -> results/eval.json
	$(PY) -m marja.evaluate

figures:             ## README figure -> docs/assets/
	$(PY) scripts/make_figures.py

gif:                  ## record the animated retrieval UI -> docs/assets/demo.gif (needs headless Chrome)
	$(PY) scripts/record_gif.py

test:
	$(PY) -m pytest

lint:
	$(PY) -m ruff check .

all: eval figures
