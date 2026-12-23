"""Small R3 study using authenticated GitHub CLI; no third-party Python packages."""
import argparse
import csv
import json
import statistics
import subprocess
from datetime import datetime, timezone
from pathlib import Path

REPO = "deepset-ai/haystack"
SEARCH = "merged:2025-01-01..2025-12-31 sort:created-desc"
FIELDS = "number,title,url,createdAt,mergedAt,additions,deletions,changedFiles,baseRefName"


def gh_json(*args):
    return json.loads(subprocess.check_output(["gh", *args], text=True, encoding="utf-8"))


def fetch(limit):
    return gh_json("pr", "list", "--repo", REPO, "--state", "merged", "--search", SEARCH,
                   "--limit", str(limit), "--json", FIELDS)


def time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def row(pr):
    merged, created = time(pr["mergedAt"]), time(pr["createdAt"])
    hours = (merged - created).total_seconds() / 3600
    assert merged.year == 2025 and hours >= 0
    assert pr["additions"] >= 0 and pr["deletions"] >= 0
    return {"pr": pr["number"], "title": pr["title"], "url": pr["url"],
            "created_at": pr["createdAt"], "merged_at": pr["mergedAt"],
            "additions": pr["additions"], "deletions": pr["deletions"],
            "changed_lines": pr["additions"] + pr["deletions"],
            "changed_files": pr["changedFiles"], "base": pr["baseRefName"],
            "integration_hours": hours}


def ranks(values):
    result = [0.0] * len(values)
    order = sorted(range(len(values)), key=values.__getitem__)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        for k in order[i:j]:
            result[k] = (i + 1 + j) / 2
        i = j
    return result


def summarize(rows):
    x = [r["changed_lines"] for r in rows]
    y = [r["integration_hours"] for r in rows]
    q1, median, q3 = statistics.quantiles(y, n=4, method="inclusive")
    return {"n": len(rows), "integration_hours": {"min": min(y), "q1": q1, "median": median,
             "q3": q3, "iqr": q3-q1, "max": max(y)},
            "changed_lines": {"min": min(x), "median": statistics.median(x), "max": max(x)},
            "spearman_rho": statistics.correlation(ranks(x), ranks(y))}


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("lab9-reports"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    assert ranks([10, 5, 5, 20]) == [3, 1.5, 1.5, 4]
    assert statistics.correlation(ranks([1, 2, 3]), ranks([3, 2, 1])) == -1.0
    subprocess.run(["gh", "auth", "status"], check=True)
    print(f"Repository: {REPO}; search: {SEARCH}", flush=True)

    # Preparation: compare actual list records with each PR's individual record.
    pilot = fetch(3)
    assert len(pilot) == 3
    comparisons = []
    for pr in pilot:
        detail = gh_json("pr", "view", str(pr["number"]), "--repo", REPO, "--json", FIELDS)
        assert all(pr[k] == detail[k] for k in ("number", "createdAt", "mergedAt", "additions", "deletions"))
        comparisons.append({"pr": pr["number"], "record": row(detail), "timestamp_and_line_counts_match": True})
    write_json(args.out / "pilot.json", comparisons)
    print("Three pilot PR records verified.", flush=True)

    raw = fetch(100)
    assert raw and len(raw) <= 100 and len({p["number"] for p in raw}) == len(raw)
    write_json(args.out / "prs.json", raw)
    rows, excluded = [], []
    for pr in raw:
        try:
            rows.append(row(pr))
        except (TypeError, ValueError, AssertionError, KeyError) as error:
            excluded.append({"pr": pr.get("number"), "reason": str(error) or "invalid timestamp or line count"})
    assert len(rows) >= 4
    with (args.out / "prs.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    order = sorted(rows, key=lambda r: (r["integration_hours"], r["pr"]))
    extreme_rows = [("fastest", r) for r in order[:2]] + [("slowest", r) for r in order[-2:]]
    inspected = []
    for group, r in extreme_rows:
        detail = gh_json("api", f"repos/{REPO}/pulls/{r['pr']}")
        inspected.append({"group": group, "pr": r["pr"], "url": r["url"], "title": r["title"],
                          "integration_hours": r["integration_hours"], "changed_lines": r["changed_lines"],
                          "comments": detail.get("comments"), "review_comments": detail.get("review_comments"),
                          "commits": detail.get("commits"),
                          "labels": [label["name"] for label in detail.get("labels", [])]})
    write_json(args.out / "extremes.json", inspected)
    summary = {"repository": REPO, "query": SEARCH, "retrieved_utc": datetime.now(timezone.utc).isoformat(),
               "returned": len(raw), "excluded": excluded,
               "returned_order_created_desc": all(time(a["createdAt"]) >= time(b["createdAt"]) for a,b in zip(raw,raw[1:])),
               **summarize(rows)}
    write_json(args.out / "summary.json", summary)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
