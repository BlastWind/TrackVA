"""Builds data/axes/energy/final/{topics.json,assignments.csv}: what the app loads.

Two-rater consensus on the first 27 topics, minus the catch-all T17, plus the five tidy-up
topics assigned by one rater. Run: python3 -I scripts/build_final_energy.py data/axes/energy
"""
import csv, json, sys

base = sys.argv[1].rstrip("/") + "/"
rd = lambda p: list(csv.DictReader(open(base + p, encoding="utf-8-sig")))
bill = {b["row_id"]: b["bill_number"] for b in rd("blind/energy_bills.csv")}
key = lambda rows: {(r["row_id"], r["topic_id"]): r for r in rows if r["topic_id"]}
r1, r2, tidy = key(rd("assign/rater1.csv")), key(rd("assign/rater2.csv")), key(rd("tidy/rater.csv"))
DROP = set(json.load(open(base + "tidy/proposal.json"))["drop"])

rows = [(k, r1[k], "agreed by two raters, not checked by a person")
        for k in r1 if k in r2 and r1[k]["end"].lower() == r2[k]["end"].lower() and k[1] not in DROP]
rows += [(k, r, "one rater, not checked by a person") for k, r in tidy.items()]
assert len({k for k, _, _ in rows}) == len(rows), "a bill is assigned to one topic twice"

topics = [t for t in json.load(open(base + "assign/topics.json"))["topics"] if t["id"] not in DROP]
topics += json.load(open(base + "tidy/new_topics.json"))["topics"]
ids = {t["id"] for t in topics}
assert all(k[1] in ids for k, _, _ in rows), "assignment to an unknown topic"
for t in topics:
    t["status"] = "draft"

json.dump({"topics": topics}, open(base + "final/topics.json", "w"), indent=1)
w = csv.writer(open(base + "final/assignments.csv", "w", newline="", encoding="utf-8"))
w.writerow(["bill_number", "topic_id", "end", "reason", "basis"])
for k, r, basis in sorted(rows, key=lambda x: (x[0][1], x[0][0])):
    w.writerow([bill[k[0]], k[1], r["end"], r["reason"], basis])
print(len(topics), "topics;", len(rows), "assignments;", len({k[0] for k, _, _ in rows}), "bills")
