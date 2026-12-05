.PHONY: run test api dashboard benchmark
run:
	python -m src.cli --input data/sample_calls.json --output reports

test:
	python -m pytest -q

api:
	uvicorn src.api.app:app --reload

dashboard:
	streamlit run dashboard/app.py

benchmark:
	python -m benchmarks.load_test --calls 1000 --workers 8
