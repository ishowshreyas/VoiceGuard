
import json
import time
import statistics
import urllib.request
import urllib.error
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed

API_URL = "http://127.0.0.1:8000/v1/calls"

# One valid sample call
sample_call = {
    "call_id": "550e8400-e29b-41d4-a716-446655440000",
    "agent_id": "agent_01",
    "session_id": "session_01",
    "started_at": "2026-12-05T10:00:00Z",
    "ended_at": "2026-12-05T10:01:00Z",
    "transcript": [
        {
            "role": "customer",
            "text": "I want to know about the investment.",
            "timestamp": "2026-12-05T10:00:10Z"
        },
        {
            "role": "agent",
            "text": "I guarantee you a profit from this investment.",
            "timestamp": "2026-12-05T10:00:20Z"
        }
    ]
}

def send_request(index):
    # Give every request a unique call ID
    payload = sample_call.copy()
    payload["call_id"] = str(uuid.uuid4())

    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    start = time.perf_counter()

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            response.read()
            status = response.status
    except urllib.error.HTTPError as error:
        status = error.code
    except Exception as error:
        print(f"Request {index} failed: {error}")
        return None

    return time.perf_counter() - start, status

def percentile(values, percent):
    sorted_values = sorted(values)
    index = round((percent / 100) * (len(sorted_values) - 1))
    return sorted_values[index]
def run_benchmark(total_requests=100, workers=1):
    print(f"Running {total_requests} requests with {workers} workers...")

    results = []
    start_time = time.perf_counter()

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [
            executor.submit(send_request, i + 1)
            for i in range(total_requests)
        ]

        for future in as_completed(futures):
            result = future.result()
            if result is not None:
                results.append(result)

    total_time = time.perf_counter() - start_time

    if not results:
        print("No successful responses.")
        return

    latencies = [result[0] for result in results]
    statuses = [result[1] for result in results]

    sorted_latencies = sorted(latencies)
    p50 = percentile(latencies, 50)
    p95 = percentile(latencies, 95)
    p99 = percentile(latencies, 99)

    print("\n--- VoiceGuard Benchmark Results ---")
    print(f"Completed requests: {len(results)}/{total_requests}")
    print(f"HTTP 201 responses: {statuses.count(201)}")
    from collections import Counter
    print("HTTP status breakdown:", Counter(statuses))  
    print(f"Total time: {total_time:.2f} seconds")
    print(f"Average latency: {statistics.mean(latencies) * 1000:.2f} ms")
    print(f"P50 latency: {p50 * 1000:.2f} ms")
    print(f"P95 latency: {p95 * 1000:.2f} ms")
    print(f"P99 latency: {p99 * 1000:.2f} ms")
    print(f"Throughput: {len(results) / total_time:.2f} requests/second")


if __name__ == "__main__":
    run_benchmark(total_requests=100, workers=5)
