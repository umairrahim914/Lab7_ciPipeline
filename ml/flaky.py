import pandas as pd

df = pd.read_csv("ml/test_runs.csv").sort_values(["test", "run"])
df["fail"] = (df["result"] == "fail").astype(int)

records = []
for test_name, group in df.groupby("test"):
    flips = int((group["fail"].diff().fillna(0) != 0).sum())
    total_runs = len(group)
    flip_rate = flips / (total_runs - 1) if total_runs > 1 else 0.0
    records.append({"test": test_name, "flips": flips, "flip_rate": flip_rate})

ranked = pd.DataFrame(records).sort_values("flip_rate", ascending=False)
for _, row in ranked.iterrows():
    print(f"{row['test']}: flip_rate={row['flip_rate']:.2f} ({int(row['flips'])} flips)")

quarantined = ranked[ranked["flip_rate"] >= 0.20]["test"].tolist()
with open("quarantine.txt", "w", encoding="utf-8") as f:
    for name in quarantined:
        f.write(name + "\n")