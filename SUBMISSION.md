# VoiceGuard: AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Shreyas Dasgupta


**Institution & Roll Identifier:** VIT Chennai | 23BCE1754


**GitHub Repository Link:** https://github.com/ishowshreyas/VoiceGuard


**Target Commit Hash:** TO BE UPDATED AFTER FINAL FREEZE

## 1. Problem Definition

Autonomous voice agents can process large volumes of customer conversations, creating risks involving unauthorized financial promises, misleading information and confidential-information disclosure. VoiceGuard addresses the challenge of continuously auditing these interactions, with the target scenario of 100,000 daily calls.

## 2. Proposed Approach

VoiceGuard is a rule-based safety auditing framework developed using Python and FastAPI. It receives structured call records, validates their metadata and transcripts, examines agent responses against configurable policy patterns, and stores potential violations for subsequent review.

Three policy categories are currently implemented:

- **Unauthorized Promise:** Detects explicit and selected implicit financial promises.
- **Misleading Information:** Detects selected statements that incorrectly imply financial certainty or absence of risk.
- **Confidential Information:** Detects selected disclosures involving another customer's credentials or account information.

Only agent transcript turns are evaluated, avoiding direct flagging of customer statements.

## 3. Architecture

The system follows this processing pipeline:

1. FastAPI receives a call through `POST /v1/calls`.
2. Pydantic schemas validate identifiers, timestamps and transcript structure.
3. A canonical JSON representation is hashed using SHA-256.
4. The database checks whether the call has already been processed.
5. The policy engine evaluates agent responses.
6. Call records and audit findings are persisted using SQLAlchemy and SQLite.
7. The API returns the processing status.

The findings endpoint allows previously stored audit results to be retrieved.

## 4. Invariants and Reliability

The implementation enforces several important invariants:

- Call identifiers must be valid UUIDs.
- Call end time must follow call start time.
- Transcript timestamps must fall within the call interval.
- Transcript turns must be chronologically ordered.
- Customer messages must not be evaluated as agent responses.
- Repeated submissions with identical payloads must not create duplicate records.
- Reuse of a call identifier with different content must produce a conflict response.

Database transactions are used to persist calls and their findings together. Integrity-error handling addresses competing submissions with the same identifier.

## 5. Testing and Empirical Results

The automated test suite currently contains 18 tests: 14 detector tests and 4 ingestion tests. The latest complete run passed all 18 tests in 2.83 seconds.

Preliminary local benchmarks used 100 unique call submissions per configuration:

| Workers | Throughput | Average latency |
|---:|---:|---:|
| 1 | 16.05 requests/sec | 61.76 ms |
| 5 | 22.05 requests/sec | 222.38 ms |
| 10 | 27.80 requests/sec | 343.08 ms |

All 300 benchmark requests returned HTTP 201 across the three runs.

These measurements are preliminary, based on a local Windows environment and SQLite. Each configuration was tested once. They do not establish production capacity for 100,000 daily calls. The increasing latency under concurrency indicates that further profiling and database evaluation are necessary.

## 6. End-to-End Demonstration

A sample call was submitted through the REST API.

Observed results:
- Initial ingestion: accepted
- Policy finding: UNAUTHORIZED_PROMISE
- Severity: HIGH
- Findings retrieved: 1
- Identical duplicate submission: already_processed

This verified call ingestion, policy detection, finding retrieval, and idempotent duplicate handling.

## 7. Scalability and Trade-offs

SQLite provides a lightweight, reproducible prototype but may limit concurrent write performance. A production deployment should evaluate PostgreSQL, distributed ingestion, message queues and horizontally scalable workers.

Regular expressions offer explainable, inexpensive detection but cannot reliably understand every contextual or semantic variation. The current rules therefore identify potential violations for review rather than claiming complete semantic verification.

## 8. AI Assistance Audit Log

AI assistance was used during implementation and debugging. One actual issue arose in the initial benchmark logic: repeated submissions reused a fixed call identifier. Because the API correctly implemented idempotency, subsequent submissions returned HTTP 200 instead of representing new ingestions. This produced misleading benchmark results.

The issue was identified by examining the HTTP status distribution and corrected by generating a unique UUID for each request. Subsequent benchmark runs returned HTTP 201 for all 100 unique submissions per run. This illustrates why generated code and performance claims require independent verification.

## 9. Conclusion

VoiceGuard provides a working foundation for auditable voice-agent safety verification, combining structured validation, policy detection, idempotent ingestion, persistent findings and automated tests. Its current limitations and preliminary performance measurements are documented to support further engineering and production-scale evaluation.
