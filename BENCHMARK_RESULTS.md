# VoiceGuard Benchmark Results

## Test Environment
- API: FastAPI
- Database: SQLite
- Test tool: Python standard library (`ThreadPoolExecutor`, `urllib`)
- Total requests per run: 100
- Request IDs: Unique UUIDs
- All requests returned HTTP 201.

## Results

| Workers | Average Latency | P50 | P95 | P99 | Throughput |
|---:|---:|---:|---:|---:|---:|
| 1 | 61.76 ms | 43.90 ms | 104.19 ms | 479.60 ms | 16.05 req/s |
| 5 | 222.38 ms | 130.42 ms | 536.80 ms | 948.43 ms | 22.05 req/s |
| 10 | 343.08 ms | 162.32 ms | 1448.31 ms | 2092.27 ms | 27.80 req/s |

## Observations
- 300 out of 300 requests were accepted.
- Throughput increased with concurrency.
- Average and tail latency also increased with concurrency.
- SQLite write contention and request queuing may contribute to the latency increase; further profiling is required.

## Limitations
- These are preliminary local measurements.
- Each configuration was tested only once.
- Results do not establish capacity for 100,000 daily calls.
- Hardware and operating-system details should be recorded before final submission.
