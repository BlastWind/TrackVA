import csv, sys
base = "/home/user/TrackVA/data/money/pair_rater/"
rows = [r["row"] for r in csv.DictReader(open(base + "work/batch_03.csv", newline=""))]
out = []
for line in open(base + "work/rater_03/judgments.txt"):
    if line.strip():
        out.append(line.rstrip("\n").split("|"))
ids = [o[0] for o in out]
assert sorted(ids) == sorted(rows) and len(set(ids)) == len(ids), (set(rows) ^ set(ids))
for o in out:
    assert len(o) == 4 and o[1] in {"same","different","unsure"} and o[2] in {"high","medium","low"} and o[3].strip()
with open(base + "rater/batch_03.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["row","suggestion","confidence","reason"]); w.writerows(out)
from collections import Counter
print(len(out), Counter(o[1] for o in out))
