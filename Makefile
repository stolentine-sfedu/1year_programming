PYTHON := ./.venv/bin/python
PIP := ./.venv/bin/pip

.PHONY: run test install freeze

run:
	$(PYTHON) ./src/main.py

test:
	$(PYTHON) -m pytest -v

install:
	$(PYTHON) -m pip install -r requirements.txt

freeze:
	$(PIP) freeze > requirements.txt
