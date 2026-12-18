"""One model rater's first read of the possible-duplicate funder pairs (data/money/METHOD.md, 2026-12-18).

  prep   write the rater's input: data/money/pair_rater/work/batch_NN.csv, the undecided pairs plus a blind test
         of pairs the user already ruled, shuffled together; the key (which row is which) goes to work/key.csv,
         which the rater is told not to open
  final  check the rater's outputs, score the blind test, write pair_suggestions.csv and the user's review file

Nothing here writes a decision: suggestions go in their own file until the user rules.
Usage: python3 -I scripts/funder_pairs.py <step> <repo root>
"""
import csv, random, sys
from collections import Counter
from pathlib import Path

BATCHES = 8
TEST_SAME = 80  # pairs the user ruled the same, mixed in blind; every pair ruled different goes in too
SEED = 20261218
SHOWN = ["row", "name_a", "kind_a", "total_a", "name_b", "kind_b", "total_b", "why_listed"]
SUGGESTIONS = ["same", "different", "unsure"]


def read_csv(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(p, fields, rows):
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def answer(r):
    return r["same_funder_your_decision"].strip().split(" ")[0].lower()


def prep(root):
    pairs = read_csv(root / "data/money/possible_same_funder.csv")
    todo = [dict(r, part="to rule") for r in pairs if not answer(r)]
    seen, ruled = set(), []
    for r in pairs:  # one copy of each ruled pair (a few are listed twice)
        k = tuple(sorted((r["name_a"], r["name_b"])))
        if answer(r) in ("same", "different") and k not in seen:
            seen.add(k)
            ruled.append(r)
    rnd = random.Random(SEED)
    diff = [r for r in ruled if answer(r) == "different"]
    same = rnd.sample([r for r in ruled if answer(r) == "same"], TEST_SAME)
    test = [dict(r, part="blind test: " + answer(r)) for r in diff + same]
    rows = todo + test
    rnd.shuffle(rows)
    for i, r in enumerate(rows, 1):
        r["row"] = f"p{i:04d}"
    work = root / "data/money/pair_rater/work"
    work.mkdir(parents=True, exist_ok=True)
    write_csv(work / "key.csv", ["row", "funder_a_id", "funder_b_id", "part"], rows)
    size = -(-len(rows) // BATCHES)
    for i in range(BATCHES):
        part = rows[i * size:(i + 1) * size]
        write_csv(work / f"batch_{i + 1:02d}.csv", SHOWN, part)
        print(f"batch_{i + 1:02d}: {len(part)} pairs")
    print(f"{len(todo)} to rule, {len(test)} blind test ({len(diff)} ruled different, {len(same)} ruled same)")


def final(root):
    out = root / "data/money/pair_rater"
    key = {r["row"]: r for r in read_csv(out / "work/key.csv")}
    got = {}
    for i in range(BATCHES):
        batch = {r["row"]: r for r in read_csv(out / f"work/batch_{i + 1:02d}.csv")}
        rated = read_csv(out / f"rater/batch_{i + 1:02d}.csv")
        assert set(r["row"] for r in rated) == set(batch), f"batch {i + 1}: rows missing or extra"
        assert len(rated) == len(batch), f"batch {i + 1}: a row rated twice"
        for r in rated:
            assert r["suggestion"] in SUGGESTIONS, r
            assert r["confidence"] in ("high", "medium", "low"), r
            assert r["reason"].strip(), r
            got[r["row"]] = dict(batch[r["row"]], **{k: r[k] for k in ("suggestion", "confidence", "reason")},
                                 **{k: key[r["row"]][k] for k in ("funder_a_id", "funder_b_id", "part")})
    # blind test: the rater against the user's own rulings
    score = Counter()
    for r in got.values():
        if r["part"].startswith("blind test"):
            score[(r["part"].split(": ")[1], r["suggestion"], r["confidence"])] += 1
    lines = ["user ruled,rater suggested,rater confidence,pairs"]
    lines += [f"{a},{b},{c},{n}" for (a, b, c), n in sorted(score.items())]
    (out / "blind_test.csv").write_text("\n".join(lines) + "\n")
    for k in ("same", "different"):
        n = sum(v for (a, _, _), v in score.items() if a == k)
        ok = sum(v for (a, b, _), v in score.items() if a == k and b == k)
        print(f"blind test, ruled {k}: rater agreed on {ok} of {n}")
    # the suggestions for the pairs still to rule, doubtful ones first, then by dollars
    todo = [r for r in got.values() if r["part"] == "to rule"]
    order = {"unsure": 0, "low": 1, "medium": 2, "high": 3}
    todo.sort(key=lambda r: (order["unsure"] if r["suggestion"] == "unsure" else order[r["confidence"]],
                             -float(r["total_a"]), -float(r["total_b"])))
    cols = ["funder_a_id", "name_a", "kind_a", "total_a", "funder_b_id", "name_b", "kind_b", "total_b", "why_listed",
            "suggestion", "confidence", "reason", "your_decision (blank = take the suggestion)"]
    write_csv(out / "pair_suggestions.csv", cols, todo)
    print(Counter((r["suggestion"], r["confidence"]) for r in todo))
    print(len(todo), "suggestions written")


def _self_check():
    assert answer({"same_funder_your_decision": "Same (user, 2026-12-18)"}) == "same"
    assert answer({"same_funder_your_decision": " "}) == ""


if __name__ == "__main__":
    _self_check()
    {"prep": prep, "final": final}[sys.argv[1]](Path(sys.argv[2]).resolve())
