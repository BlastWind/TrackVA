"""Candidate pairs of 2026 draft topics that may be one question drafted under two subjects.

The plan (2026-12-18): a topic has exactly one subject; where the same question was drafted under two subjects,
the user picks one home subject and the copies are merged. This script only finds candidates, cheaply:
  - shared bills: the two topics, in different subjects, hold at least one bill in common;
  - wording: the questions share at least 30% of their content words (Jaccard), with no bill in common.
Nothing is merged here. Output: data/axes/session2026/review/overlap_candidates.csv

Usage: python3 -I scripts/topic_overlaps.py <repo root>
"""
import csv, itertools, json, re, sys
from collections import defaultdict
from pathlib import Path

STOP = set("a an the of to for on in and or by how what which whether may must be is are from with its their at as "
           "who when much state virginia law rules rule".split())


def words(q):
    # crude singular: taxes -> taxe, drones -> drone, policies -> policy; the same rule on both sides is all it needs
    return {re.sub(r"ies$", "y", w) if w.endswith("ies") else w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w
            for w in re.findall(r"[a-z]+", q.lower())} - STOP


def jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0


def candidates(topics, bills_of):
    out = []
    for x, y in itertools.combinations(sorted(topics), 2):
        tx, ty = topics[x], topics[y]
        if tx["subject"] == ty["subject"]:
            continue
        shared = bills_of[x] & bills_of[y]
        j = jaccard(words(tx["question"]), words(ty["question"]))
        if shared or j >= 0.3:
            out.append((x, y, sorted(shared), j))
    out.sort(key=lambda c: (-len(c[2]), -c[3], c[0], c[1]))
    return out


def main(root):
    final = root / "data/axes/session2026/final"
    topics = {t["id"]: t for t in json.load(open(final / "topics.json"))["topics"]}
    bills_of = defaultdict(set)
    with open(final / "assignments.csv", encoding="utf-8", newline="") as f:
        for a in csv.DictReader(f):
            bills_of[a["topic_id"]].add(a["bill_number"])
    rows = []
    for x, y, shared, j in candidates(topics, bills_of):
        tx, ty = topics[x], topics[y]
        rows.append({"pair": f"P{len(rows) + 1:03d}", "topic_1": x, "subject_1": tx["subject"], "question_1": tx["question"],
                     "end_a_1": tx["end_a"], "end_b_1": tx["end_b"], "bills_1": len(bills_of[x]),
                     "topic_2": y, "subject_2": ty["subject"], "question_2": ty["question"],
                     "end_a_2": ty["end_a"], "end_b_2": ty["end_b"], "bills_2": len(bills_of[y]),
                     "shared_bills": " ".join(shared), "word_overlap": f"{j:.2f}"})
    out = root / "data/axes/session2026/review"
    out.mkdir(exist_ok=True)
    with open(out / "overlap_candidates.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} candidate pairs ({sum(1 for r in rows if r['shared_bills'])} share a bill)")


def _selfcheck():
    assert words("Rules on the use of drones") == {"use", "drone"}
    t = {"a-1": {"subject": "a", "question": "Taxes on firearms sales"}, "b-1": {"subject": "b", "question": "Taxes on firearms sales"},
         "a-2": {"subject": "a", "question": "Taxes on firearms sales"}, "b-2": {"subject": "b", "question": "School lunch"}}
    got = candidates(t, defaultdict(set, {"a-2": {"HB1"}, "b-2": {"HB1"}}))
    assert [(x, y) for x, y, _, _ in got] == [("a-2", "b-2"), ("a-1", "b-1"), ("a-2", "b-1")], got  # same subject never paired


if __name__ == "__main__":
    _selfcheck()
    main(Path(sys.argv[1]).resolve())
