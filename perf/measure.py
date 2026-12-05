# perf/measure.py
import json
import sys
import time
import tracemalloc
from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]

tracemalloc.start()
times_ms = []
for _ in range(200):
    start = time.perf_counter()
    parse_orders(SAMPLE)
    end = time.perf_counter()
    times_ms.append((end - start) * 1000.0)

_, peak_bytes = tracemalloc.get_traced_memory()
tracemalloc.stop()

times_ms.sort()
p95_ms = times_ms[int(0.95 * len(times_ms)) - 1]
p99_ms = times_ms[int(0.99 * len(times_ms)) - 1]
peak_memory_kb = peak_bytes / 1024.0

with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump(
        {
            "p95_ms": p95_ms,
            "p99_ms": p99_ms,
            "peak_memory_kb": peak_memory_kb,
        },
        f,
        indent=2,
    )