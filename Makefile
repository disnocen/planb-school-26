PYTHON ?= python3.11
PIP ?= $(PYTHON) -m pip
VENDOR_REPO := vendor/bip-frost-signing
BIP445_REFERENCE_COMMIT := 63cf0cc986d98a326245a2811eae4eef256cc80d
export PYTHONPATH := $(CURDIR)/src:$(PYTHONPATH)

.PHONY: setup fetch-bip445 fixtures test exercise1 exercise2 exercise3 slides clean

setup:
	$(PYTHON) -m ensurepip --upgrade
	$(PIP) install -r requirements.txt
	$(PIP) install -e .

fetch-bip445:
	mkdir -p vendor
	if [ -d "$(VENDOR_REPO)/.git" ]; then \
		echo "Using existing $(VENDOR_REPO); not fetching or updating it."; \
		git -C "$(VENDOR_REPO)" rev-parse HEAD; \
	else \
		git clone https://github.com/siv2r/bip-frost-signing.git "$(VENDOR_REPO)"; \
		git -C "$(VENDOR_REPO)" checkout "$(BIP445_REFERENCE_COMMIT)"; \
	fi

fixtures:
	$(PYTHON) -m frost_workshop.fixtures

test:
	pytest -q

exercise1:
	$(PYTHON) exercises/exercise_1_happy_path/00_instructor_solution.py

exercise2:
	$(PYTHON) exercises/exercise_2_nonce_failure/00_instructor_solution.py

exercise3:
	$(PYTHON) exercises/exercise_3_bad_partial_sig/00_instructor_solution.py

slides:
	if command -v marp >/dev/null 2>&1; then \
		marp slides/frost_bip445_workshop.md; \
	else \
		echo "Marp is not installed. Read slides/frost_bip445_workshop.md as Markdown."; \
	fi

clean:
	rm -rf .pytest_cache .mypy_cache build dist src/*.egg-info
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
