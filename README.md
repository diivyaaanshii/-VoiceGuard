# VoiceGuard — AI Voice Agent Safety & Invariant Auditor

A reproducible, solo-built reference implementation for **Problem 4: AI Voice Agent Safety & Invariant Verification**.

VoiceGuard ingests voice-agent transcripts (text transcripts; speech-to-text is intentionally out of scope), evaluates them using deterministic policy checks plus an optional semantic-evaluation adapter, verifies audit invariants, and produces machine-readable reports.

## What is included

- FastAPI endpoints for single-call and batch auditing.
- Deterministic rule engine with configurable policies.
- Optional semantic evaluator interface; deterministic mock evaluator works offline.
- Three-way outcomes: `SAFE`, `VIOLATION`, `REVIEW_REQUIRED`.
- SQLite persistence with unique call IDs and idempotent duplicate handling.
- Audit records include policy/evaluator versions and reasons.
- Streamlit dashboard for viewing audit results.
- Pytest suite for rules, edge cases, idempotency, API, and invariants.
- Synthetic sample data and a benchmark script.
- Dockerfile and pinned dependencies.

> This is a demonstrator, not a certified compliance product. Sample policies are illustrative and must be replaced with organization-approved policies before real deployment. It does not process audio or connect to telephony systems.

## Quick start (Windows / VS Code)

1. Install Python 3.11 or 3.12.
2. Extract this ZIP and open the `voiceguard-yubi-challenge` folder in VS Code.
3. Open Terminal in VS Code.

### One-command end-to-end sample run

```bash
python -m pip install -r requirements.txt
make run
```

On Windows without `make`:

```powershell
python -m pip install -r requirements.txt
python -m src.cli --input data/sample_calls.json --output reports
```

The command evaluates the sample calls and writes:
- `reports/audit_results.json`
- `reports/summary.json`

### Run tests

```bash
python -m pytest -q
```

### Run the API

```bash
uvicorn src.api.app:app --reload
```

Open http://127.0.0.1:8000/docs.

### Run the dashboard

In a second terminal:

```bash
streamlit run dashboard/app.py
```

The dashboard reads `reports/audit_results.json` by default. Run the sample CLI first.

### Run a benchmark

```bash
python -m benchmarks.load_test --calls 1000 --workers 8
```

This is a local synthetic benchmark, not evidence of production capacity. Record your machine, Python version, dataset size, and command alongside any reported result.

### Docker

```bash
docker build -t voiceguard .
docker run --rm -v "${PWD}/reports:/app/reports" voiceguard
```

PowerShell mount equivalent:

```powershell
docker run --rm -v "${PWD}/reports:/app/reports" voiceguard
```

## Architecture

```text
JSON transcript batch
        |
        v
Schema validation / normalization
        |
        +-------------------------------+
        |                               |
        v                               v
Deterministic policy engine      Semantic evaluator adapter
        |                         (offline mock by default)
        +---------------+---------------+
                        |
                        v
                 Risk aggregation
                        |
                        v
                Invariant verification
                        |
                        v
             SQLite idempotent repository
                        |
                        v
                JSON audit report
                        |
                 API / Dashboard
```

## Evaluation semantics

- `VIOLATION`: one or more configured policies were deterministically or semantically breached.
- `REVIEW_REQUIRED`: an evaluator failed, a transcript is incomplete/ambiguous, or a potential contextual issue needs human review.
- `SAFE`: all configured checks completed and no configured violation was found. This is not a guarantee of legal or regulatory compliance.

A duplicate `call_id` is not reprocessed or inserted twice. The existing audit record is returned with `duplicate=true` in the API response.

## Policy configuration

Edit `src/engine/policies.py`. Each policy has an ID, description, severity, detection terms, and optional required phrase. The starter rules are intentionally simple and transparent. Extend them with contextual evaluators and labelled test data rather than treating keyword matching as sufficient.

## Project layout

```text
src/
  api/             FastAPI routes and schemas
  engine/          policy rules, semantic adapter, risk aggregation
  ingestion/       normalization and validation
  storage/         SQLite repository
  verification/    invariant checks
  cli.py           batch evaluation command
  main.py          API entry point
dashboard/
data/
tests/
benchmarks/
reports/            generated output (created at runtime)
```

## Important engineering limitations

1. The default semantic evaluator is a deterministic mock. It is useful for reproducible local tests, not equivalent to a real LLM.
2. The policy examples are illustrative and keyword-based; production use requires reviewed policies, multilingual handling, robust semantic evaluation, privacy controls, access control, retention rules, and human escalation.
3. The local SQLite store is suitable for a demo, not a high-volume distributed deployment. At higher scale, use a durable queue, partitioned storage, worker pools, tenant isolation, and backpressure.
4. The included benchmark measures this implementation on your machine only. Do not claim 100,000 calls/day without workload modelling and representative load tests.
5. No real customer data should be added to the sample project.

## AI assistance audit

Complete the AI Assistance Audit Log in `SUBMISSION.md` honestly. List the AI tools actually used, review generated code, and document a real flaw you found and corrected. Do not invent a bug or claim testing you did not perform.
