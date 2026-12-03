VENV := .venv
PY := $(VENV)/bin/python

.PHONY: help venv data test lint check-data eval process

help: ## Show the targets
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-12s %s\n", $$1, $$2}'

venv: $(VENV)/.done ## Create the virtualenv with dev tools
$(VENV)/.done: pyproject.toml
	python3 -m venv $(VENV)
	$(PY) -m pip install -q --upgrade pip
	$(PY) -m pip install -q -e '.[dev]'
	touch $@

data: venv ## Regenerate the synthetic catalogue, statements and expected answers
	$(PY) -m royalty.synth data

check-data: venv ## Fail if the committed data differs from a fresh generation
	$(PY) -m royalty.synth data
	git diff --exit-code -- data

test: venv ## Run the tests
	$(PY) -m pytest -q

lint: venv ## Lint and check formatting
	$(VENV)/bin/ruff check .
	$(VENV)/bin/ruff format --check .

eval: venv ## Measure matching against the expected answers (writes out/evaluation.md)
	$(PY) -m royalty.evaluate

process: venv ## Process one statement: make process FILE=data/statements/harbour_2026Q3.csv
	$(PY) -m royalty.process $(FILE)
