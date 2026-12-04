VENV := .venv
PY := $(VENV)/bin/python

.PHONY: help venv data test lint check-data eval eval-llm impact process api up up-llm down logs import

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

MODELS ?= qwen2.5:7b
eval-llm: venv ## Compare rules only with local models: make eval-llm MODELS=qwen2.5:3b,qwen2.5:7b (needs Ollama)
	$(PY) -m royalty.evaluate --models $(MODELS)

impact: venv ## Estimate time saved from measured outcomes and stated assumptions (IMPACT_MODELS=qwen2.5:7b optional)
	$(PY) -m royalty.impact $(if $(IMPACT_MODELS),--models $(IMPACT_MODELS),)

process: venv ## Process one statement: make process FILE=data/statements/harbour_2026Q3.csv
	$(PY) -m royalty.process $(FILE)

api: venv ## Run the service locally on :8000 (without Docker)
	$(VENV)/bin/uvicorn royalty.api:app --port 8000 --reload

up: ## Start the service and n8n in Docker
	docker compose up -d --build --wait

up-llm: ## Start the service, n8n and Ollama, and pull the model (qwen2.5:7b) on first run
	LLM_PROVIDER=ollama docker compose --profile llm up -d --build --wait
	docker compose exec -T ollama ollama pull qwen2.5:7b

import: ## Import the workflow into n8n (OVERWRITES your edits in n8n: ID and credentials)
	docker compose exec -T n8n n8n import:workflow --input=/workflows/statement-intake.json

down: ## Stop the stack (n8n data and models are kept in their volumes)
	docker compose --profile llm down

logs: ## Follow the service and n8n logs
	docker compose logs -f --tail=50
