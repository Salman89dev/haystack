"""Cross-check the archived measurements against raw upstream PR records."""
import csv
import json
import math
import statistics
from datetime import datetime
from pathlib import Path

path = Path(__file__).resolve().parent / "results"
raw = json.loads((path / "prs.json").read_text(encoding="utf-8"))
summary = json.loads((path / "summary.json").read_text(encoding="utf-8"))
with (path / "prs.csv").open(encoding="utf-8", newline="") as stream:
    rows = list(csv.DictReader(stream))
assert len(rows) == len(raw) == summary["n"] == 100
assert len({r["pr"] for r in rows}) == len(rows)
for original, measured in zip(raw, rows):
    assert str(original["number"]) == measured["pr"]
    assert original["url"] == measured["url"]
    start = datetime.fromisoformat(original["createdAt"].replace("Z", "+00:00"))
    end = datetime.fromisoformat(original["mergedAt"].replace("Z", "+00:00"))
    assert end.year == 2025 and end >= start
    assert math.isclose((end-start).total_seconds()/3600, float(measured["integration_hours"]))
    assert original["additions"] + original["deletions"] == int(measured["changed_lines"])


def rank(values):
    return [sum(v < target for v in values) + (sum(v == target for v in values)+1)/2 for target in values]


x = [int(r["changed_lines"]) for r in rows]
y = [float(r["integration_hours"]) for r in rows]
q1, median, q3 = statistics.quantiles(y, n=4, method="inclusive")
rho = statistics.correlation(rank(x), rank(y))
for key, value in {"q1": q1, "median": median, "q3": q3, "iqr": q3-q1, "min": min(y), "max": max(y)}.items():
    assert math.isclose(value, summary["integration_hours"][key])
assert math.isclose(rho, summary["spearman_rho"])
print(f"Verified {len(rows)} PR records; median {median:.4f} h; IQR {q3-q1:.4f} h; Spearman rho {rho:.6f}.")
