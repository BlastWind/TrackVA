"""Merge hand-written label parts (id|label|reason) into environment_labels.csv and verify against the input."""
import csv
import glob
import os

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
parts = sorted(glob.glob(os.path.join(W, "scripts", "environment_labels_parts", "part*.txt")))
rows = []
for p in parts:
    with open(p, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rid, label, reason = line.rstrip("\n").split("|", 2)
                rows.append((rid, label, reason))

with open(os.path.join(W, "data", "partB", "blind", "environment_bills.csv"), newline="", encoding="utf-8") as f:
    ids = [r["row_id"] for r in csv.DictReader(f)]

assert [r[0] for r in rows] == ids, "row_ids differ from input (missing, duplicate or out of order)"
assert all(r[1] in ("pro", "anti", "unrelated") for r in rows), "invalid label"
assert all(r[2].strip() and "|" not in r[2] for r in rows), "bad reason"

out = os.path.join(W, "data", "partB", "labels", "environment_labels.csv")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["row_id", "label", "reason"])
    w.writerows(rows)

with open(out, newline="", encoding="utf-8") as f:
    back = list(csv.DictReader(f))
assert [r["row_id"] for r in back] == ids and len(set(ids)) == len(ids)
counts = {}
for r in back:
    counts[r["label"]] = counts.get(r["label"], 0) + 1
print(len(back), "rows;", counts)
