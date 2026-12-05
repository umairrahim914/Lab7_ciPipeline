import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 600

files_changed = rng.integers(1, 40, n)
lines_changed = rng.integers(5, 1500, n)
deps_updated = rng.integers(0, 8, n)
test_duration_trend = np.round(rng.uniform(-0.25, 0.75, n), 3)
author_recent_commits = rng.integers(0, 25, n)

score = (
    -3.2
    + 0.04 * files_changed
    + 0.0015 * lines_changed
    + 0.25 * deps_updated
    + 0.8 * test_duration_trend
    + 0.02 * author_recent_commits
    + rng.normal(0, 0.35, n)
)
prob = 1.0 / (1.0 + np.exp(-score))
failed = (rng.random(n) < prob).astype(int)

df = pd.DataFrame({
    "files_changed": files_changed,
    "lines_changed": lines_changed,
    "deps_updated": deps_updated,
    "test_duration_trend": test_duration_trend,
    "author_recent_commits": author_recent_commits,
    "failed": failed,
})
df.to_csv("ml/build_history.csv", index=False)

tests = ["test_a", "test_b", "test_c", "test_d", "test_e"]
fail_rates = {"test_a": 0.0, "test_b": 0.0, "test_c": 0.35, "test_d": 0.40, "test_e": 0.05}

rows = []
for t in tests:
    for r in range(1, 21):
        outcome = "fail" if rng.random() < fail_rates[t] else "pass"
        rows.append({"test": t, "run": r, "result": outcome})

pd.DataFrame(rows).to_csv("ml/test_runs.csv", index=False)