# VoiceGuard: AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Shreyas Dasgupta  
**Institution & Roll Identifier:** VIT Chennai | 23BCE1754  
**GitHub Repository Link:** https://github.com/ishowshreyas/VoiceGuard  
**Target Commit Hash:** TO BE UPDATED AFTER FINAL FREEZE

## 1. Problem Definition

Autonomous voice agents process large volumes of customer conversations, creating risks involving unauthorized financial promises, misleading information and confidential-information disclosure. VoiceGuard addresses continuous auditing of these interactions, targeting the challenge scenario of 100,000 daily calls.

## 2. Solution Approach with Use Case

VoiceGuard receives structured call records through a REST API, validates metadata and transcripts, evaluates agent responses against configurable policy patterns, and stores potential violations for review.

Three policy categories are implemented:

- **Unauthorized Promise:** Detects explicit and selected implicit financial promises.
- **Misleading Information:** Detects selected statements implying financial certainty or absence of risk.
- **Confidential Information:** Detects selected disclosures involving another customer's credentials or account information.

Only agent transcript turns are evaluated. Rule-based detection was chosen for explainability and low computational overhead, with the trade-off that contextual and semantic variations may be missed.

## 3. User Interface Design

A separate graphical frontend is not implemented. VoiceGuard exposes REST API endpoints, with interactive API documentation available through FastAPI Swagger UI at `/docs`. This supports testing and inspection of ingestion and audit-finding retrieval.

## 4. System Architecture & Technical Approach

The processing pipeline is:

1. FastAPI receives a call through `POST /v1/calls`.
2. Pydantic validates identifiers, timestamps and transcript structure.
3. Canonical JSON is hashed using SHA-256.
4. The database checks for previously processed calls.
5. The policy engine evaluates agent responses using regular expressions.
6. SQLAlchemy persists call records and findings in SQLite.
7. The API returns the processing status.

## 5. Invariants, Concurrency & Edge Conditions

The implementation enforces:

- Valid UUID call identifiers.
- Call end time after call start time.
- Transcript timestamps within the call interval.
- Chronological transcript ordering.
- Customer messages excluded from agent-policy evaluation.
- Identical duplicate submissions do not create duplicate records.
- Reusing a call ID with different content produces a conflict.

Calls and findings are persisted transactionally. Integrity-error handling addresses competing submissions using the same identifier.

The 18 automated tests cover policy detection, negated statements, customer-message exclusion, confidential-information patterns, duplicate ingestion and timestamp validation. Dedicated high-concurrency stress testing remains future work.

## 6. Empirical Benchmarks & Performance Metrics

The automated suite contains 18 tests: 14 detector tests and 4 ingestion tests. The latest local run passed all 18 in 11.47 seconds.

Preliminary benchmarks used 100 unique submissions per configuration:

| Workers | Throughput | Average latency | P95 latency
|---:|---:|---:|
| 1 | 16.05 requests/sec | 61.76 ms | 104.19 ms
| 5 | 22.05 requests/sec | 222.38 ms | 536.80 ms
| 10 | 27.80 requests/sec | 343.08 ms | 1,448.31 ms

All 300 requests returned HTTP 201.

Environment: Windows, Python 3.9.7, AMD Ryzen 5 3500U with Radeon Vega Mobile Gfx, 5.89 GB reported physical memory, and SQLite. Each configuration was tested once using 100 unique submissions. These preliminary local results do not establish production capacity for 100,000 daily calls.

## 7. Trade-Off Analysis & Scalability Limits

SQLite simplifies deployment and reproducibility but can constrain concurrent writes. At 10× workload, database write contention, request queuing and increasing latency are expected bottlenecks; these have not yet been experimentally measured.

A production design would evaluate PostgreSQL, queue-based ingestion, horizontally scaled audit workers, connection pooling and monitoring.

Regular expressions provide inexpensive, explainable detection but lack complete contextual understanding. More extensive adversarial datasets and semantic evaluation are needed to measure false positives and false negatives.

## 8. AI Assistance Audit Log

ChatGPT (OpenAI) was used for implementation guidance, code review, debugging and documentation.

An actual benchmark-logic issue occurred when repeated submissions reused a fixed call ID. Correct idempotency handling caused subsequent requests to return HTTP 200 rather than represent new ingestions, producing misleading benchmark results. Inspection of the HTTP status distribution identified the issue. Generating a fresh UUID for each request corrected it, and subsequent runs returned HTTP 201 for all 100 unique submissions per configuration.

All reported test and benchmark results were independently executed and checked locally.
