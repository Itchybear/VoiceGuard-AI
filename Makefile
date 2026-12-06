.PHONY: run dashboard api audit test benchmark
run:
	python -m src.main sample_data/conversations.csv --json-out sample_audit_report.json

dashboard:
	streamlit run dashboard/app.py --server.headless true

api:
	python -m src.api --db voiceguard.db

audit:
	python -m src.main sample_data/conversations.csv --json-out audit_report.json

test:
	pytest -q

benchmark:
	python -m benchmarks.benchmark --count 10000
