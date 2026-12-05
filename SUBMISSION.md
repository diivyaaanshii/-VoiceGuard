# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** [Full Name]  
**Institution & Roll Identifier:** [College Name | Roll Number]  
**GitHub Repository Link:** [Repository URL]  
**Target Commit Hash:** [Exact commit SHA]

## 1. Problem Definition
VoiceGuard audits text transcripts produced by autonomous voice agents. It identifies configured policy violations, records explainable findings, and ensures that incomplete or failed evaluations are not silently treated as safe. The prototype focuses on transcript-level auditing; audio capture, speech recognition, and telephony integration are outside scope.

## 2. Solution Approach with Use Case
1. An evaluator submits one transcript or a batch with a unique call ID and speaker-labelled turns.
2. The ingestion layer validates and normalizes the input.
3. A deterministic policy engine checks explicit rules.
4. A semantic-evaluator adapter adds contextual findings. The default mock adapter is offline and replaceable.
5. Findings are aggregated into `SAFE`, `VIOLATION`, or `REVIEW_REQUIRED`.
6. Invariants are checked before persistence.
7. Results are stored idempotently and exposed through an API, JSON report, and dashboard.

The hybrid design prioritizes deterministic enforcement for explicit rules while allowing contextual evaluation to be added behind an interface. The offline mock keeps builds reproducible and avoids requiring secrets.

## 3. User Interface Design
A Streamlit dashboard displays total calls, outcome counts, risk distribution, and per-call findings. FastAPI Swagger documentation provides an API interface. The primary batch workflow is also available through the CLI.

## 4. System Architecture & Technical Approach
Python 3.11+, FastAPI, Pydantic, SQLite, and Streamlit are used. Transcript turns are represented as validated records. The rule engine evaluates normalized agent utterances against versioned policy definitions. A semantic evaluator interface isolates probabilistic model integration from the core pipeline. SQLite uses `call_id` as a primary key to enforce uniqueness for this single-node prototype.

Risk is an ordinal severity aggregation (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`), not a calibrated probability. Findings retain policy IDs, descriptions, evidence excerpts, and evaluator source.

## 5. Invariants, Concurrency & Edge Conditions
- A call ID has at most one persisted audit record.
- Duplicate submissions return the existing record rather than creating another.
- Evaluation errors result in `REVIEW_REQUIRED`, never an implicit `SAFE`.
- Every accepted audit has an explicit outcome and policy/evaluator version.
- Empty or malformed inputs are rejected or marked for review.
- Customer data is not shared across records by application-level aggregation.

Tests cover policy matches, benign transcripts, empty input, duplicate IDs, malformed requests, evaluator failure, and API behavior. SQLite uniqueness protects against duplicate inserts in this local prototype. A production multi-worker design requires transaction and retry testing against its chosen database.

## 6. Empirical Benchmarks & Performance Metrics
Run `python -m benchmarks.load_test --calls 1000 --workers 8` and record the actual output, hardware, OS, Python version, and command here. Do not report unmeasured throughput or latency. Detection precision/recall require a separately labelled representative dataset; the bundled synthetic examples are not sufficient to claim production accuracy.

**Measured environment:** [Fill in]  
**Dataset / workload:** [Fill in]  
**P50 / P95 / P99 latency:** [Fill in]  
**Throughput:** [Fill in]  
**Detection precision / recall (if measured):** [Fill in]

## 7. Trade-Off Analysis & Scalability Limits
SQLite and synchronous batch processing simplify reproducibility and local execution but limit write concurrency and horizontal scaling. At 10× load, a production design would introduce a durable message broker, stateless API replicas, worker pools, partitioned event storage, bounded queues, retry/dead-letter handling, and separate analytics storage. Semantic model calls would need batching, timeout budgets, caching where safe, and circuit breakers. Tenant isolation, encryption, retention, access controls, and audit-log integrity require production-grade implementation.

## 8. AI Assistance Audit Log (Mandatory)
**Tools used:** [List the AI assistants and development tools actually used, including versions if known.]

**Example of a real issue discovered during development:** [Describe an actual generated suggestion or implementation defect you personally observed. Include the failing test or reproduction.]

**Diagnosis:** [Explain why it was wrong.]

**Correction and verification:** [Explain the code change and the test/command that verified it.]

Do not submit this section with placeholders. Be accurate about AI assistance and your own validation.
