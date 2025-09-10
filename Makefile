PY=python3

.PHONY: run-server run-client test lint format deps

run-server:
	$(PY) -m app.server_main

run-client:
	$(PY) -m app.client_main

test:
	pytest

lint:
	ruff check .

format:
	black .

deps:
	$(PY) -m pip install -r requirements.txt


