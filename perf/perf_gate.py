
import json
import os
import sys

p95_limit = float(os.environ.get("MAX_P95_PCT", "10"))
p99_limit = float(os.environ.get("MAX_P99_PCT", "20"))
mem_limit = float(os.environ.get("MAX_MEM_PCT", "15"))

with open("perf/baseline.json", encoding="utf-8") as f:
    base = json.load(f)
with open("perf/current.json", encoding="utf-8") as f:
    curr = json.load(f)

breaches = []
if curr["p95_ms"] > base["p95_ms"] * (1 + p95_limit / 100.0):
    breaches.append(f"p95: {curr['p95_ms']:.2f}ms vs {base['p95_ms']:.2f}ms (+{p95_limit}% max)")
if curr["p99_ms"] > base["p99_ms"] * (1 + p99_limit / 100.0):
    breaches.append(f"p99: {curr['p99_ms']:.2f}ms vs {base['p99_ms']:.2f}ms (+{p99_limit}% max)")
if curr["peak_memory_kb"] > base["peak_memory_kb"] * (1 + mem_limit / 100.0):
    breaches.append(
        f"peak_memory: {curr['peak_memory_kb']:.1f}KB vs {base['peak_memory_kb']:.1f}KB (+{mem_limit}% max)"
    )

if breaches:
    print("Perf gate failed ->", " | ".join(breaches))
    sys.exit(1)

print("Performance OK")