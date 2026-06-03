.PHONY: test lint compile demo validate

test:
	python3 -m pytest -o cache_dir=/tmp/agent-framework-decision-matrix-pytest-cache

lint:
	python3 -m ruff check .

compile:
	python3 -m compileall src tests

demo:
	python3 -m src.decision_matrix --scenario regulated_enterprise
	python3 -m src.decision_matrix --scenario graph_heavy_orchestration --json

validate: test lint compile demo

