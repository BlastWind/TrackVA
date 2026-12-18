"""Apply the plan's keep rule to the 2026 draft topics and list the result (plan.md, "How axes are found", step 3
as changed after the energy test): keep a topic if real bills sit at both ends, or if at least two bills at one
end drew a contested final passage vote. Otherwise it is "a subject, not yet a question".

Counted bills only: main assignments at end A or B (side provisions and mixed bills do not count).
Contested: the rule in app/export_json.py (the smaller of yeas and nays is at least 10% of their sum).
Nothing is removed: the list is for the user's ruling. Needs app/trackva.db.
Output: data/axes/session2026/review/keep_rule.csv

Usage: python3 -I scripts/topic_keep_rule.py <repo root>
"""
import csv, sqlite3, sys
from pathlib import Path


def verdict(bills_a, bills_b, contested_a, contested_b):
    if bills_a and bills_b:
        return "keep: bills at both ends"
    if contested_a >= 2 or contested_b >= 2:
        return "keep: contested votes at one end"
    return "subject, not yet a question"


def main(root):
    con = sqlite3.connect(f"file:{root / 'app/trackva.db'}?mode=ro", uri=True)
    hot = {b for b, y, n in con.execute("SELECT bill_id, yeas, nays FROM roll_call WHERE stage = 'final passage'")
           if y + n and min(y, n) * 10 >= y + n}
    rows = []
    for tid, subject, question in con.execute("SELECT id, subject_id, question FROM topic ORDER BY subject_id, id").fetchall():
        ends = {"A": set(), "B": set()}
        for b, end in con.execute("SELECT bill_id, end FROM assignment WHERE topic_id = ? AND centrality = 'main' AND end IN ('A','B')", (tid,)):
            ends[end].add(b)
        laws = {e: sum(1 for b in ends[e] if con.execute("SELECT 1 FROM outcome WHERE bill_id = ? AND outcome = 'became law'", (b,)).fetchone())
                for e in "AB"}
        ca, cb = len(ends["A"] & hot), len(ends["B"] & hot)
        rows.append({"topic_id": tid, "subject": subject, "question": question,
                     "bills_a": len(ends["A"]), "bills_b": len(ends["B"]), "contested_a": ca, "contested_b": cb,
                     "became_law_a": laws["A"], "became_law_b": laws["B"],
                     "verdict": verdict(len(ends["A"]), len(ends["B"]), ca, cb), "your_ruling": ""})
    out = root / "data/axes/session2026/review/keep_rule.csv"
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    for k, v in Counter(r["verdict"] for r in rows).most_common():
        print(f"{v:4} {k}")
    print("with no counted bill at all:", sum(1 for r in rows if not r["bills_a"] and not r["bills_b"]))


assert verdict(1, 1, 0, 0) == "keep: bills at both ends"
assert verdict(5, 0, 2, 0) == "keep: contested votes at one end" and verdict(0, 3, 0, 2).startswith("keep")
assert verdict(5, 0, 1, 0) == "subject, not yet a question" and verdict(0, 0, 0, 0) == "subject, not yet a question"

if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
