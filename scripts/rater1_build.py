"""Merge rater1 batch files (row|topic|end|reason) into rater1.csv and verify. Run: python3 -I scripts/rater1_build.py"""
import csv, glob, json, os
from collections import Counter
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(W, "data/axes/energy")
topics = {t["id"] for t in json.load(open(os.path.join(A, "assign/topics.json")))["topics"]}
ids = [r["row_id"] for r in csv.DictReader(open(os.path.join(A, "blind/energy_bills.csv"), newline=""))]
rows = []
for f in sorted(glob.glob(os.path.join(A, "work/rater1/b*.txt"))):
    for line in open(f):
        if line.strip():
            parts = line.rstrip("\n").split("|")
            assert len(parts) == 4, line
            rows.append(parts)
assert len(ids) == 290 and {r[0] for r in rows} == set(ids), set(ids) ^ {r[0] for r in rows}
for rid, t, e, reason in rows:
    assert reason and ((t == "" and e == "none") or (t in topics and e in ("A", "B", "mixed"))), (rid, t, e)
assert len({(r[0], r[1]) for r in rows}) == len(rows), "duplicate"
per = Counter(r[0] for r in rows)
assert all(per[r[0]] == 1 for r in rows if r[2] == "none"), "none row mixed with assignments"
rows.sort(key=lambda r: (r[0], r[1]))
with open(os.path.join(A, "assign/rater1.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["row_id", "topic_id", "end", "reason"]); w.writerows(rows)
print("rows", len(rows), "no-topic bills", sum(r[2] == "none" for r in rows))
c = Counter((r[1], r[2]) for r in rows if r[1])
for t in sorted(topics):
    print(t, {e: c[(t, e)] for e in ("A", "B", "mixed") if c[(t, e)]})
