PYTHON := ./venv/bin/python

.PHONY: run test install

run:
	$(PYTHON) ./src/main.py

test:
	$(PYTHON) -m pytest -v

install:
	$(PYTHON) -m pip install -r requirements.txt
