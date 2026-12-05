# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Divyanshi Diwan  
**Institution & Roll Identifier:** Vellore Institute of Technology | [Enter official roll number]  
**GitHub Repository Link:** https://github.com/diivyaaanshii/-VoiceGuard  
**Target Commit Hash:** [Update after final submission commit]

## 1. Problem Definition

VoiceGuard is a transcript-level auditing platform designed to identify safety and policy violations in autonomous voice-agent conversations.

It evaluates speaker-labelled transcripts, detects configured policy violations, generates explainable findings, and verifies that failed or incomplete evaluations are not silently classified as safe.

The prototype focuses on transcript-level auditing. Audio capture, speech recognition, and telephony integration are outside its current scope.

## 2. Solution Approach with Use Case

VoiceGuard uses a hybrid evaluation architecture combining deterministic policy checks with a replaceable semantic-evaluation interface.

The workflow is:

1. An evaluator submits a transcript or batch of transcripts with unique call IDs.
2. The ingestion layer validates and normalizes the input.
3. The deterministic rule engine checks configured policies.
4. The semantic evaluator adapter contributes additional contextual findings. The default implementation is an offline deterministic mock.
5. The risk-scoring engine aggregates findings into SAFE, VIOLATION, or REVIEW_REQUIRED.
6. Invariant checks validate the audit result before persistence.
7. Results are stored in SQLite and exposed through REST API endpoints and a Streamlit dashboard.

**Example use case:** A financial-services voice agent tells a customer that their loan approval is guaranteed. VoiceGuard detects the configured FIN-001 policy violation, records the evidence, assigns a HIGH risk level, and returns a VIOLATION outcome.

The hybrid architecture keeps explicit policy enforcement deterministic while allowing a more capable semantic model to be integrated later.

## 3. User Interface Design

The project provides:

- **FastAPI:** REST endpoints for health checks, single-call auditing, batch auditing, and retrieving stored audit records.
- **Swagger UI:** Interactive API documentation available at `/docs`.
- **Streamlit dashboard:** Displays audit outcomes, risk distribution, and individual findings.
- **CLI:** Supports local batch evaluation and report generation.

The dashboard currently uses generated audit report data rather than a live API connection.

## 4. System Architecture & Technical Approach

**Technology stack:**

- Python 3.12
- FastAPI
- Pydantic
- SQLite
- Streamlit
- Pytest
- Git and GitHub

The ingestion module validates transcript structure and speaker roles. The deterministic policy engine evaluates agent utterances against versioned policy definitions.

The semantic evaluator interface isolates contextual evaluation from the main audit pipeline. The default mock evaluator supports reproducible offline testing without external API credentials.

The risk-scoring module aggregates findings using ordinal severity levels: LOW, MEDIUM, HIGH, and CRITICAL. These are severity classifications, not calibrated probabilities.

Each audit contains its call ID, agent ID, outcome, risk, findings, policy version, evaluator version, and evaluation timestamp.

## 5. Invariants, Concurrency & Edge Conditions

The implementation enforces the following invariants:

- A call ID can have at most one persisted audit record.
- Duplicate submissions return the existing record rather than inserting another.
- Critical policy findings take priority and produce a VIOLATION outcome.
- Semantic evaluator failures cannot silently produce SAFE.
- Every accepted audit contains an explicit outcome and version information.
- Invalid transcript structures are rejected through input validation.
- System evaluation failures are distinguished from agent policy violations.

SQLite uses a unique call ID and `INSERT OR IGNORE` for idempotent persistence.

**Testing performed:**

- Policy matching and benign transcript tests.
- Input validation and malformed request tests.
- Duplicate call ID and storage tests.
- API endpoint tests.
- Invariant validation tests.
- Semantic evaluator failure handling.
- Critical finding priority and mixed-severity edge cases.

Final automated test result: **16 tests passed.**

This is a single-node prototype. Production multi-worker deployment would require additional transaction, retry, and distributed concurrency testing.

## 6. Empirical Benchmarks & Performance Metrics

A synthetic in-process benchmark was executed using the deterministic audit pipeline.

**Measured environment:**
- Python: 3.12
- Operating environment: Windows PowerShell
- Available system memory: 16 GB
- CPU model: Not recorded

**Dataset / workload:**
- 5,000 synthetic audit calls
- 8 workers
- In-process evaluation using the deterministic/mock evaluator
- No HTTP, SQLite persistence, network calls, or production LLM inference included in the measurement

**Measured results:**

| Metric | Result |
|---|---:|
| Calls processed | 5,000 |
| Workers | 8 |
| Elapsed time | 0.19 seconds |
| Throughput | 26,380.42 calls/second |
| P50 latency | 0.015 ms |
| P95 latency | 0.024 ms |
| P99 latency | 0.042 ms |

**Detection precision / recall:** Not measured. A representative labelled dataset is required before making accuracy claims.

These measurements describe synthetic in-process execution only and should not be interpreted as production API or deployment capacity.

## 7. Trade-Off Analysis & Scalability Limits

SQLite and synchronous processing simplify local development, reproducibility, and testing. However, they limit write concurrency and horizontal scalability.

For a larger deployment, the architecture could be extended with:

- A durable message broker and asynchronous processing.
- Stateless API replicas and worker pools.
- Partitioned audit storage.
- Retry and dead-letter handling.
- Bounded queues and backpressure.
- Semantic evaluator timeouts and circuit breakers.
- Tenant isolation, encryption, access controls, and retention policies.

The current policy rules are illustrative and keyword-based. The semantic evaluator is a deterministic mock, not a production LLM. Real deployment would require reviewed policies, labelled evaluation data, stronger contextual detection, and human escalation.

## 8. AI Assistance Audit Log

**AI tools used:**

- ChatGPT (GPT-6): Architecture discussion, code guidance, debugging assistance, test-case design, and documentation support.
- Visual Studio Code: Code editing and project development.
- Git and GitHub: Version control and repository hosting.
- Python and Pytest: Implementation execution and automated validation.

**Actual issue discovered during development:**

During edge-case testing, a critical privacy-policy finding could be downgraded to REVIEW_REQUIRED when the semantic evaluator failed.

**Diagnosis:**

The original risk aggregation logic handled evaluator failure before checking the severity of policy findings. This meant a CRITICAL privacy violation could lose priority because of an unrelated semantic evaluation error.

**Correction and verification:**

The risk aggregation logic was updated to prioritize CRITICAL and HIGH policy findings before handling semantic evaluator failures. SYSTEM findings were also separated from agent policy findings so that an evaluator failure would not incorrectly become an agent violation.

A regression test was added to verify that a critical policy violation remains a VIOLATION even when semantic evaluation fails. Another test verifies that CRITICAL findings take priority over HIGH findings.

The final automated test suite completed successfully with **16 passed**.

All reported results are based on local execution and testing. The semantic evaluator and sample policies remain prototype implementations rather than production-certified safety controls.