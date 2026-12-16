.PHONY: test api lint check core

test: core
	cd backend && python -m pytest

core:
	cd Packages/DropletCore && swift test

api:
	cd backend && python -m droplet_api serve --provider auto

lint:
	cd backend && ruff check . && mypy --strict droplet_api

check:
	python tools/independent_check.py
