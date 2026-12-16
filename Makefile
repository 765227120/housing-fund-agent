.PHONY: install run test eval validate coverage smoke

install:
	python3.11 -m venv .venv
	.venv/bin/pip install -r requirements.txt

run:
	.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000

test:
	.venv/bin/pytest -q

eval:
	.venv/bin/python eval/run_eval.py

validate:
	.venv/bin/python scripts/validate_facts.py

coverage:
	.venv/bin/python scripts/check_coverage.py

smoke:
	.venv/bin/python scripts/smoke_test.py
