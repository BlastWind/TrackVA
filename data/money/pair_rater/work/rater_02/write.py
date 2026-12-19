import csv, sys, collections
base = "/home/user/TrackVA/data/money/pair_rater/"
rows = [r["row"] for r in csv.DictReader(open(base + "work/batch_02.csv", newline=""))]
out = []
for line in open(base + "work/rater_02/judgments.txt"):
    line = line.strip()
    if line:
        out.append(line.split("|"))
ids = [o[0] for o in out]
assert sorted(ids) == sorted(rows) and len(set(ids)) == len(ids), set(rows) ^ set(ids)
for o in out:
    assert len(o) == 4 and o[1] in ("same", "different", "unsure") and o[2] in ("high", "medium", "low") and o[3].strip()
with open(base + "rater/batch_02.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["row", "suggestion", "confidence", "reason"]); w.writerows(out)
print(len(out), collections.Counter(o[1] for o in out))
