import json
import subprocess
import sys
from pathlib import Path

import joblib
import pandas as pd

MODEL_PATH = Path("ml/model.joblib")
RISK_LEVEL_PATH = Path("risk_level.txt")
RISK_COMMENT_PATH = Path("risk_comment.md")


def get_diff_stats(base_ref: str) -> dict:
    try:
        numstat = subprocess.check_output(
            ["git", "diff", "--numstat", f"{base_ref}...HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        numstat = ""

    lines_changed = 0
    files_changed = 0
    deps_updated = 0

    for line in numstat.splitlines():
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        added, deleted, filepath = parts[0], parts[1], parts[2]
        files_changed += 1
        if added.isdigit():
            lines_changed += int(added)
        if deleted.isdigit():
            lines_changed += int(deleted)
        if Path(filepath).name in {"requirements.txt", "package.json", "pyproject.toml"}:
            deps_updated = 1

    return {
        "lines_changed": lines_changed,
        "files_changed": files_changed,
        "deps_updated": deps_updated,
        "author_recent_commits": 1,
        "test_duration_trend": 0.0,
    }


def align_features(row_df: pd.DataFrame, model) -> pd.DataFrame:
    if hasattr(model, "feature_names_in_"):
        expected_cols = list(model.feature_names_in_)
        for col in expected_cols:
            if col not in row_df.columns:
                row_df[col] = 0
        return row_df[expected_cols]
    return row_df


def classify_risk(prob: float) -> str:
    if prob >= 0.70:
        return "HIGH"
    if prob >= 0.40:
        return "MEDIUM"
    return "LOW"


def main() -> int:
    base_ref = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
    stats = get_diff_stats(base_ref)
    row_df = pd.DataFrame([stats])

    if MODEL_PATH.exists():
        model = joblib.load(MODEL_PATH)
        aligned_df = align_features(row_df, model)
        if hasattr(model, "predict_proba"):
            prob = float(model.predict_proba(aligned_df)[0][1])
        else:
            prob = float(model.predict(aligned_df)[0])
    else:
        prob = min(1.0, (stats["lines_changed"] / 200.0) + 0.25 * stats["deps_updated"])

    risk_level = classify_risk(prob)
    RISK_LEVEL_PATH.write_text(f"{risk_level}\n", encoding="utf-8")

    comment = (
        f"### Change Risk Assessment\n"
        f"- **Risk Level:** `{risk_level}` (score: `{prob:.3f}`)\n"
        f"- **Lines Changed:** `{stats['lines_changed']}`\n"
        f"- **Files Changed:** `{stats['files_changed']}`\n"
        f"- **Dependencies Updated:** `{stats['deps_updated']}`\n"
    )
    RISK_COMMENT_PATH.write_text(comment, encoding="utf-8")
    print(f"Predicted risk: {risk_level} ({prob:.3f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())