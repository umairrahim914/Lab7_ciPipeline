import os
import subprocess
import sys
import joblib
import numpy as np
import pandas as pd

FEATURES = [
    "files_changed",
    "lines_changed",
    "deps_updated",
    "test_duration_trend",
    "author_recent_commits",
]


def diff_features(base):
    files_changed = 0
    lines_changed = 0
    deps_updated = 0

    try:
        out = subprocess.run(
            ["git", "diff", "--numstat", f"{base}...HEAD"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        for line in out.strip().splitlines():
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            added_str, deleted_str, path = parts[0], parts[1], parts[2]
            files_changed += 1
            added = int(added_str) if added_str.isdigit() else 0
            deleted = int(deleted_str) if deleted_str.isdigit() else 0
            lines_changed += added + deleted
            if path.endswith("requirements.txt"):
                deps_updated += added
    except subprocess.CalledProcessError:
        pass

    try:
        commits_out = subprocess.run(
            ["git", "rev-list", "--count", "-n", "30", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        author_recent_commits = int(commits_out) if commits_out.isdigit() else 0
    except subprocess.CalledProcessError:
        author_recent_commits = 0

    test_duration_trend = round(min(1.0, lines_changed / 1000.0), 3)

    return {
        "files_changed": files_changed,
        "lines_changed": lines_changed,
        "deps_updated": deps_updated,
        "test_duration_trend": test_duration_trend,
        "author_recent_commits": author_recent_commits,
    }


base_ref = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
feats = diff_features(base_ref)
row_df = pd.DataFrame([[feats[f] for f in FEATURES]], columns=FEATURES)

model = joblib.load("ml/model.joblib")
prob = float(model.predict_proba(row_df)[0][1])

if prob < 0.30:
    level = "LOW"
elif prob <= 0.60:
    level = "MEDIUM"
else:
    level = "HIGH"

if hasattr(model, "coef_"):
    scores = model.coef_[0] * row_df.iloc[0].to_numpy()
elif hasattr(model, "feature_importances_"):
    scores = model.feature_importances_ * row_df.iloc[0].to_numpy()
else:
    scores = np.zeros(len(FEATURES))

ranked_indices = np.argsort(scores)[::-1]
top_reasons = [f"{FEATURES[i]} ({feats[FEATURES[i]]})" for i in ranked_indices[:2]]

summary_line = f"Build risk: {level} ({prob:.2f})"
print(summary_line)
print("Top reasons:", ", ".join(top_reasons))

with open("risk_level.txt", "w", encoding="utf-8") as f:
    f.write(level + "\n")

with open("risk_comment.md", "w", encoding="utf-8") as f:
    f.write(f"### {summary_line}\n\n")
    f.write(f"- **Top reasons:** {', '.join(top_reasons)}\n")
    f.write(
        f"- **Signals:** files={feats['files_changed']}, lines={feats['lines_changed']}, "
        f"deps={feats['deps_updated']}, duration_trend={feats['test_duration_trend']}, "
        f"recent_commits={feats['author_recent_commits']}\n"
    )

github_output = os.environ.get("GITHUB_OUTPUT")
if github_output:
    with open(github_output, "a", encoding="utf-8") as f:
        f.write(f"level={level}\n")