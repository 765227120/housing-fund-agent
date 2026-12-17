.PHONY: install run test eval validate coverage verify review smoke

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

verify:
	.venv/bin/python scripts/verify_sources.py --check-urls

review:
	.venv/bin/python scripts/build_review_queue.py
	.venv/bin/python scripts/apply_review.py

run-baseline:
	.venv/bin/python scripts/run_baseline.py --mode stub

smoke:
	.venv/bin/python scripts/smoke_test.py
