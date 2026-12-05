# VoiceGuard — AI Voice Agent Safety & Invariant Verification

## 1. Project Overview

VoiceGuard is a rule-based safety auditing framework designed to inspect AI voice-agent conversations and identify potential policy violations.

It accepts call records through a REST API, validates incoming data, detects potential violations in agent responses, and stores audit findings for later review.

The project addresses the challenge of continuously auditing autonomous voice agents operating at a scale of 100,000 daily calls.

## 2. Key Features

- REST API built with FastAPI.
- Structured call and transcript validation.
- Detection of unauthorized financial promises.
- Detection of misleading financial statements.
- Detection of confidential-information disclosure.
- Agent-only transcript analysis.
- SHA-256 payload hashing for duplicate detection.
- Idempotent call ingestion.
- Persistent storage using SQLAlchemy and SQLite.
- Automated tests for validation and policy detection.

## 3. Architecture

The processing workflow is:

1. Receive a call record through the ingestion API.
2. Validate call metadata and transcript timestamps.
3. Generate a canonical payload hash.
4. Check for duplicate call submissions.
5. Run the policy detection engine against agent transcript turns.
6. Store the call and audit findings in the database.
7. Return the ingestion status.

### Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.9 |
| API | FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| Policy detection | Python regular expressions |
| Testing | Pytest |
| Benchmarking | Python standard library |

## 4. Project Structure

```text
VoiceGuard/
├── src/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── policy_engine/
│       └── detector.py
├── tests/
│   ├── test_detector.py
│   └── test_ingestion.py
├── .github/
│   └── workflows/
│       └── tests.yml
├── sample_call.json
├── demo.ps1
├── benchmark.py
├── BENCHMARK_RESULTS.md
├── detector_manual_demo.py
├── requirements.txt
├── Dockerfile
├── .gitignore
├── README.md
└── SUBMISSION.md
```

## 5. Installation

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## 6. Running VoiceGuard

Start the API from the project root:

```powershell
uvicorn src.main:app --host 127.0.0.1 --port 8000
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### Health Check

```text
GET http://127.0.0.1:8000/health
```

### Interactive API Documentation

```text
http://127.0.0.1:8000/docs
```

### Call Ingestion Endpoint

```text
POST http://127.0.0.1:8000/v1/calls
```

### One-Command End-to-End Demonstration

VoiceGuard includes `sample_call.json`, a sample conversation containing an intentionally unsafe financial promise.

After installing dependencies and activating the virtual environment, execute the following command from the project root:

```powershell
.\demo.ps1
```

The script:

1. Checks whether the VoiceGuard API is already running.
2. Starts the API if necessary.
3. Waits for the health endpoint.
4. Generates a fresh UUID for the demonstration call.
5. Submits the sample call through the REST API.
6. Retrieves the resulting audit findings.
7. Stops the server if the script started it.

Expected result:

- Submission status: `accepted`
- Finding category: `UNAUTHORIZED_PROMISE`
- Severity: `HIGH`
- Evidence: `I guarantee you a profit`

The original `sample_call.json` remains unchanged. Each execution generates a new call ID, allowing the demonstration to be repeated without reusing an existing submission.

## 7. Automated Testing

Run the complete test suite:

```powershell
python -m pytest -v
```

Latest recorded result: 18 tests passed in 2.83 seconds.

## 8. Performance Evaluation

Preliminary local benchmark results using 100 requests per configuration:

| Workers | Throughput | Average Latency |
|---:|---:|---:|
| 1 | 16.05 requests/sec | 61.76 ms |
| 5 | 22.05 requests/sec | 222.38 ms |
| 10 | 27.80 requests/sec | 343.08 ms |

These are preliminary measurements from a local Windows environment using SQLite. They do not establish production capacity for 100,000 daily calls.

See `BENCHMARK_RESULTS.md` for additional measurements and limitations.

## 9. Limitations and Future Improvements

- The current detector uses regular-expression rules rather than full semantic language understanding.
- More extensive labelled datasets are required to measure precision and recall.
- PostgreSQL or another production database should be evaluated for higher write concurrency.
- Distributed processing and queue-based ingestion could support larger workloads.
- Production deployment requires authentication, monitoring, retention controls and operational security.

## 10. Project Objective

VoiceGuard aims to provide an auditable and extensible foundation for validating the safety and reliability of autonomous voice agents.
