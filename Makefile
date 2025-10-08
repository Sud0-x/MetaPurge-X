SHELL := /bin/bash

.PHONY: build package test lint install-offline install-dev clean

VENV ?= .venv
PYTHON ?= python3
PIP ?= pip3

build: ## Build single-binary using PyInstaller
	@if [ ! -d ".venv" ]; then python3 -m venv .venv; fi
	@.venv/bin/python -m pip install --upgrade pip
	@.venv/bin/python -m pip install -e .[dev]
	@bash scripts/build_bundle.sh

package: ## Build wheel/sdist (optional)
	@$(PYTHON) -m pip install build
	@$(PYTHON) -m build

install-dev: ## Install dev dependencies
	@$(PYTHON) -m pip install -e .[dev]

install-offline: ## Install from local wheelhouse (populate using pip download)
	@$(PIP) install --no-index --find-links=wheelhouse -r requirements.txt

lint:
	@ruff check .
	@black --check .

format:
	@black .

test:
	@pytest -q

clean:
	rm -rf build dist *.spec __pycache__ .pytest_cache $(VENV)

# Offline dependency cache instructions
# 1) Create wheelhouse: pip download -r requirements.txt -d wheelhouse
# 2) Install offline: make install-offline
