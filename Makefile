PYTHON ?= python3
ARCHIVE := data/uci-501.zip
URL := https://archive.ics.uci.edu/static/public/501/beijing+multi+site+air+quality+data.zip
SHA256 := b04da438b2f331ac0ffd45aebdfec0d20d2367feb5f6948c4b1f7ce1191e33c4

.PHONY: data
data: $(ARCHIVE)
	printf '%s  %s\n' "$(SHA256)" "$(ARCHIVE)" | sha256sum --check

$(ARCHIVE):
	mkdir -p data
	@set -eu; tmp=$$(mktemp data/download.XXXXXX); trap 'rm -f "$$tmp"' EXIT; \
	curl -fLsS --retry 2 "$(URL)" -o "$$tmp"; \
	printf '%s  %s\n' "$(SHA256)" "$$tmp" | sha256sum --check; \
	mv "$$tmp" "$@"

.PHONY: test coverage
test:
	$(PYTHON) -m unittest discover -s tests -v

coverage: data
	mkdir -p build
	@set -eu; tmp=$$(mktemp build/coverage.XXXXXX); trap 'rm -f "$$tmp"' EXIT; \
	$(PYTHON) station_coverage.py "$(ARCHIVE)" --year 2015 > "$$tmp"; \
	mv "$$tmp" build/coverage-2015.csv

.venv/.plotting-ready: requirements.lock
	$(PYTHON) -m venv .venv
	.venv/bin/python -m pip install --disable-pip-version-check -r requirements.lock
	touch $@

.PHONY: reproduce
reproduce: coverage .venv/.plotting-ready
	$(PYTHON) analyze.py
	.venv/bin/python plot_results.py
