#!/usr/bin/env python3
"""Score the axis-finding test: two raters assigned bills to topics and ends.

Run:  python3 -I scripts/score_axes.py data/axes/energy OUTDIR
      (--rater1 / --rater2 override the default assign/rater1.csv, assign/rater2.csv)

Prints a plain-text report and writes one CSV per section into OUTDIR.
Only aggregates are written: no member-level vote rows (votes.csv is derived
from original LIS files and is git-ignored).
Standard library only. Self-checks run on every start.
"""
import argparse
import csv
import json
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations

CONTESTED_SHARE = 0.10   # smaller of Y and N must be at least this share of Y+N
MIN_SHARED = 20          # members voting Y or N on both bills for a pair to count
MIN_PER_END = 2          # consensus bills needed at an end for it to count as real
MIN_BILLS = 3            # under this many consensus bills: "too few bills"
MIN_CONTESTED = 2        # contested votes needed for "one end, contested"
ENDS = ("A", "B", "mixed")


def die(msg):
    sys.exit("score_axes: " + msg)


# ---------- pure pieces (self-checked below) ----------

def kappa(a, b):
    """Cohen's kappa for two equal-length lists of yes/no decisions. None if undefined."""
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe == 1 else (po - pe) / (1 - pe)


def contested(y, n):
    return y + n > 0 and min(y, n) >= CONTESTED_SHARE * (y + n)


def orient(votes, end):
    """votes: member -> +1 (Y) / -1 (N). End A keeps the sign, end B flips it."""
    sign = {"A": 1, "B": -1}[end]
    return {m: sign * v for m, v in votes.items()}


def corr(u, v):
    """Pearson correlation over members in both. None if under MIN_SHARED or no variance."""
    shared = sorted(set(u) & set(v))
    n = len(shared)
    if n < MIN_SHARED:
        return None
    x, y = [u[m] for m in shared], [v[m] for m in shared]
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((i - mx) ** 2 for i in x)
    syy = sum((j - my) ** 2 for j in y)
    if sxx == 0 or syy == 0:
        return None
    return sum((i - mx) * (j - my) for i, j in zip(x, y)) / (sxx * syy) ** 0.5


def companion_counts(pairs, assign):
    """(pairs scored, pairs with identical assignments, of those both with no topic)."""
    scored = [(a, b) for a, b in pairs if a in assign and b in assign]
    same = [(a, b) for a, b in scored if assign[a] == assign[b]]
    return len(scored), len(same), sum(1 for a, _ in same if not assign[a])


def item_ends(items, assign, topic):
    """Scorecard items counted once each: Counter of A/B/mixed/'companions differ'.

    items: item number -> row ids. An item counts at an end when every one of its
    rows that is assigned to the topic has that end.
    """
    out = Counter()
    for rows in items.values():
        ends = {assign[r][topic] for r in rows if topic in assign.get(r, {})}
        if ends:
            out[ends.pop() if len(ends) == 1 else "companions differ"] += 1
    return out


def status(n_a, n_b, n_mixed, n_contested):
    if n_a >= MIN_PER_END and n_b >= MIN_PER_END:
        return "two real ends"
    if n_a + n_b + n_mixed < MIN_BILLS:
        return "too few bills"
    if n_contested >= MIN_CONTESTED:
        return "one end, contested"
    return "one end, uncontested"


RULES = [
    f'"two real ends": at least {MIN_PER_END} consensus bills at end A and at least {MIN_PER_END} at end B.',
    f'otherwise "too few bills": under {MIN_BILLS} consensus bills (A + B + mixed).',
    f'otherwise "one end, contested": at least {MIN_CONTESTED} consensus bills with a contested final passage vote in either chamber.',
    'otherwise "one end, uncontested".',
    "Rules are applied in that order. A topic with 1 bill at the smaller end is treated as one-ended.",
]


def self_check():
    assert abs(kappa([1, 1, 0, 0], [1, 0, 0, 0]) - 0.5) < 1e-9
    assert kappa([1, 0, 1, 0], [1, 0, 1, 0]) == 1
    assert kappa([0, 0], [0, 0]) is None
    assert contested(36, 4) and not contested(37, 3) and not contested(0, 0)
    # Same coalition on two bills: unoriented +1; a bill at A and one at B pull opposite ways.
    v = {f"m{i}": (1 if i < 12 else -1) for i in range(MIN_SHARED)}
    assert orient(v, "A") == v and orient(v, "B")["m0"] == -1
    assert abs(corr(v, v) - 1) < 1e-9
    assert abs(corr(orient(v, "A"), orient(v, "B")) + 1) < 1e-9
    assert abs(corr(orient(v, "B"), orient(v, "B")) - 1) < 1e-9
    assert corr(v, {m: 1 for m in v}) is None                 # unanimous: no variance
    assert corr(v, dict(list(v.items())[:MIN_SHARED - 1])) is None  # too few shared members
    asg = {"a": {"T1": "A"}, "b": {"T1": "A"}, "c": {"T1": "B"}, "d": {}, "e": {}}
    assert companion_counts([("a", "b"), ("a", "c"), ("d", "e"), ("a", "zz")], asg) == (3, 2, 1)
    # Item 1 has two companions at A (counted once); item 2 is at B; item 3's companions differ.
    items = {"1": ["a", "b"], "2": ["c"], "3": ["a", "c"], "4": ["d"]}
    assert item_ends(items, asg, "T1") == Counter({"A": 1, "B": 1, "companions differ": 1})
    assert status(2, 2, 0, 0) == "two real ends"
    assert status(2, 0, 0, 5) == "too few bills"
    assert status(5, 1, 0, 2) == "one end, contested"
    assert status(5, 0, 0, 1) == "one end, uncontested"


# ---------- loading ----------

def read_csv(path, need):
    if not os.path.isfile(path):
        die(f"file not found: {path}")
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in need if c not in (reader.fieldnames or [])]
        if missing:
            die(f"{path}: missing column(s) {missing}; found {reader.fieldnames}")
        return list(reader)


def load_rater(path, name, bills, topics):
    """row_id -> {topic_id: end}; an empty dict means the rater gave no topic."""
    if not os.path.isfile(path):
        die(f"{name} file not found: {path}\n"
            f"  Both rater files are required. Pass --rater1/--rater2 to use other paths.")
    out, problems = {}, []
    for i, r in enumerate(read_csv(path, ["row_id", "topic_id", "end"]), start=2):
        row, topic, end = r["row_id"].strip(), r["topic_id"].strip(), r["end"].strip()
        end = end.upper() if end.upper() in ("A", "B") else end.lower()
        cur = out.setdefault(row, {})
        if row not in bills:
            problems.append(f"line {i}: unknown row_id {row!r}")
        elif not topic:
            if end not in ("none", ""):
                problems.append(f"line {i}: empty topic_id but end is {end!r}")
            cur[None] = "none"
        elif topic not in topics:
            problems.append(f"line {i}: unknown topic_id {topic!r}")
        elif end not in ENDS:
            problems.append(f"line {i}: end must be A, B or mixed, got {end!r}")
        elif cur.get(topic, end) != end:
            problems.append(f"line {i}: {row} {topic} given two different ends")
        else:
            cur[topic] = end
    for row, cur in out.items():
        if None in cur and len(cur) > 1:
            problems.append(f"{row}: has both a 'none' line and topic lines")
        cur.pop(None, None)
    if problems:
        die(f"{path}: {len(problems)} problem(s):\n  " + "\n  ".join(problems[:20]))
    return out


def load_final_passage(path):
    """(row_id, chamber) -> {votes: member -> +1/-1, y, n, block}, plus notes on what was found."""
    need = ["row_id", "vote_id", "chamber", "member_id", "vote", "final_passage",
            "history_date", "history_line"]
    by_vote = defaultdict(list)
    for r in read_csv(path, need):
        if r["final_passage"] == "yes":
            by_vote[(r["row_id"], r["chamber"], r["vote_id"])].append(r)
    latest, dupes = {}, 0
    for (row, chamber, vote_id), rows in by_vote.items():
        date = datetime.strptime(rows[0]["history_date"], "%m/%d/%Y")
        if (row, chamber) in latest:
            dupes += 1
        if (row, chamber) not in latest or (date, vote_id) > latest[(row, chamber)][0]:
            latest[(row, chamber)] = ((date, vote_id), rows)
    fp = {}
    for key, (_, rows) in latest.items():
        votes = {r["member_id"]: (1 if r["vote"] == "Y" else -1)
                 for r in rows if r["vote"] in ("Y", "N")}  # X and A are missing
        y = sum(1 for v in votes.values() if v == 1)
        fp[key] = {"votes": votes, "y": y, "n": len(votes) - y,
                   "block": "block vote" in rows[0]["history_line"].lower(),
                   "members": {r["member_id"] for r in rows}}
    return fp, dupes


# ---------- output ----------

def fmt(x):
    if x is None:
        return ""
    return f"{x:.2f}" if isinstance(x, float) else str(x)


class Report:
    def __init__(self, outdir):
        self.outdir = outdir
        os.makedirs(outdir, exist_ok=True)

    def say(self, *lines):
        print("\n".join(lines))

    def head(self, title):
        print("\n" + title + "\n" + "=" * len(title))

    def table(self, name, header, rows):
        rows = [[fmt(c) for c in r] for r in rows]
        with open(os.path.join(self.outdir, name + ".csv"), "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([header] + rows)
        if not rows:
            print("  (none)")
            return
        widths = [max(len(str(r[i])) for r in [header] + rows) for i in range(len(header))]
        for r in [header] + rows:
            print("  " + "  ".join(str(c).ljust(w) for c, w in zip(r, widths)).rstrip())


def pct(k, n):
    return f"{k}/{n} ({100 * k / n:.0f}%)" if n else "0/0"


def mean(xs):
    return sum(xs) / len(xs) if xs else None


# ---------- main ----------

def main():
    self_check()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("base", help="e.g. data/axes/energy")
    ap.add_argument("outdir")
    ap.add_argument("--rater1")
    ap.add_argument("--rater2")
    args = ap.parse_args()
    base = args.base
    p = lambda *parts: os.path.join(base, *parts)

    topics_path = p("assign", "topics.json")
    if not os.path.isfile(topics_path):
        die(f"file not found: {topics_path}")
    with open(topics_path, encoding="utf-8") as f:
        topic_list = json.load(f)["topics"]
    topics = [t["id"] for t in topic_list]
    with open(p("keys", "topic_kinds.json"), encoding="utf-8") as f:
        kinds = json.load(f)

    bill_rows = read_csv(p("keys", "energy_rows.csv"), ["row_id", "bill_number", "role"])
    bills = {r["row_id"]: r for r in bill_rows}
    r1_all = load_rater(args.rater1 or p("assign", "rater1.csv"), "rater1", bills, set(topics))
    r2_all = load_rater(args.rater2 or p("assign", "rater2.csv"), "rater2", bills, set(topics))

    # Everything below uses only bills that both raters covered.
    covered = [b for b in bills if b in r1_all and b in r2_all]
    r1 = {b: r1_all[b] for b in covered}
    r2 = {b: r2_all[b] for b in covered}
    cons = {b: {t: e for t, e in r1[b].items() if r2[b].get(t) == e} for b in covered}
    raters = [("rater1", r1), ("rater2", r2), ("consensus", cons)]
    name = lambda b: bills[b]["bill_number"]

    rep = Report(args.outdir)
    rep.say("AXIS-FINDING TEST: SCORES",
            f"Base: {base}",
            f"Bills in key: {len(bills)}. Covered by rater1: {len(r1_all)}, by rater2: {len(r2_all)}, "
            f"by both: {len(covered)}. Topics: {len(topics)}.",
            "Consensus = assignments where both raters gave the same topic and the same end.")
    if len(covered) < len(bills):
        rep.say(f"WARNING: {len(bills) - len(covered)} bill(s) are missing from a rater file and are "
                "left out of every section.")
    rep.say("", "Topics:")
    for t in topic_list:
        rep.say(f"  {t['id']} [{kinds.get(t['id'], '?')}] {t['question']}")
        rep.say(f"        A: {t['end_a']}", f"        B: {t['end_b']}")

    # 1. Inter-rater agreement
    rep.head("1. Inter-rater agreement")
    rows, conflicts, end_agree = [], [], {}
    for t in topics:
        both = [b for b in covered if t in r1[b] and t in r2[b]]
        same = [b for b in both if r1[b][t] == r2[b][t]]
        conflicts += [(b, name(b), t, r1[b][t], r2[b][t]) for b in both
                      if {r1[b][t], r2[b][t]} == {"A", "B"}]
        end_agree[t] = (len(same), len(both))
        rows.append([t, len(both), sum(1 for b in covered if t in r1[b] and t not in r2[b]),
                     sum(1 for b in covered if t in r2[b] and t not in r1[b]), len(same)])
    rep.table("1_agreement_by_topic", ["topic", "both", "only_rater1", "only_rater2", "same_end"], rows)
    n = len(covered)
    any_topic = [b for b in covered if r1[b] or r2[b]]
    k = kappa([t in r1[b] for b in covered for t in topics],
              [t in r2[b] for b in covered for t in topics])
    overall = [
        ["bills with identical (topic, end) sets", pct(sum(r1[b] == r2[b] for b in covered), n)],
        ["bills with identical topic sets", pct(sum(set(r1[b]) == set(r2[b]) for b in covered), n)],
        ["same, among bills either rater gave a topic: identical (topic, end) sets",
         pct(sum(r1[b] == r2[b] for b in any_topic), len(any_topic))],
        ["same, among bills either rater gave a topic: identical topic sets",
         pct(sum(set(r1[b]) == set(r2[b]) for b in any_topic), len(any_topic))],
        [f"Cohen's kappa, assigned or not, over {n} bills x {len(topics)} topics", fmt(k)],
    ]
    rep.say("")
    rep.table("1_agreement_overall", ["measure", "value"], overall)
    rep.say("", f"Direct end conflicts (same topic, A vs B): {len(conflicts)}")
    rep.table("1_end_conflicts", ["row_id", "bill", "topic", "rater1", "rater2"], conflicts)

    # 2. Both ends
    rep.head("2. Bills at each end")
    rows, n_end = [], {}
    for t in topics:
        c = {who: Counter(a[b][t] for b in covered if t in a[b]) for who, a in raters}
        n_end[t] = c["consensus"]
        flag = "" if min(c["consensus"]["A"], c["consensus"]["B"]) >= MIN_PER_END else \
            f"under {MIN_PER_END} consensus bills at an end"
        rows.append([t] + [c[who][e] for who, _ in raters for e in ENDS] + [flag])
    rep.table("2_ends", ["topic"] + [f"{w}_{e}" for w in ("r1", "r2", "cons") for e in ENDS]
              + ["flag"], rows)

    # 3. Controls
    rep.head("3. Controls")
    controls = [b for b in covered if bills[b]["role"] == "control"]
    rep.table("3_controls", ["rater", "control_rows", "left_with_no_topic"],
              [[who, len(controls), sum(1 for b in controls if not a[b])] for who, a in raters[:2]])

    # 4. Companions
    rep.head("4. Companion pairs given identical assignments")
    comp = read_csv(p("keys", "companions.csv"),
                    ["row_id_a", "row_id_b", "introduced_summaries_same_text"])
    comp_pairs = {frozenset((r["row_id_a"], r["row_id_b"])) for r in comp}
    rows = []
    for same_text in ("yes", "no"):
        pairs = [(r["row_id_a"], r["row_id_b"]) for r in comp
                 if r["introduced_summaries_same_text"] == same_text]
        for who, a in raters[:2]:
            scored, same, both_none = companion_counts(pairs, a)
            rows.append([same_text, who, scored, same, fmt(same / scored if scored else None), both_none])
    rep.table("4_companions", ["summaries_same_text", "rater", "pairs", "identical",
                               "share", "identical_because_both_no_topic"], rows)

    # 5. Scorecard consistency
    rep.head("5. Scorecard items by end (the group supports every item)")
    items = defaultdict(list)
    for r in read_csv(p("keys", "scorecard_rows.csv"), ["row_id", "item_no", "position"]):
        if r["row_id"] in r1:
            items[r["item_no"]].append(r["row_id"])
    rep.say(f"Scorecard items: {len(items)} (companions sharing an item number count once). "
            "An item with companions at different ends is counted under 'differ'.")
    rows, splits = [], []
    for t in topics:
        c = {who: item_ends(items, a, t) for who, a in raters}
        if not any(c.values()):
            continue
        who_split = [who for who, _ in raters if c[who]["A"] and c[who]["B"]]
        if who_split:
            splits.append(f"{t} ({', '.join(who_split)})")
        rows.append([t] + [c[who][e] for who, _ in raters for e in ("A", "B", "mixed", "companions differ")]
                    + ["SPLIT" if who_split else ""])
    rep.table("5_scorecard", ["topic"] + [f"{w}_{e}" for w in ("r1", "r2", "cons")
                                          for e in ("A", "B", "mixed", "differ")] + ["flag"], rows)
    rep.say("", "Topics where scorecard items sit at both A and B: " + ("; ".join(splits) or "none"))

    # 6. Vote coherence
    rep.head("6. Vote coherence (consensus assignments, final passage votes, per chamber)")
    fp, dupes = load_final_passage(p("keys", "2026_csv", "votes.csv"))
    known = {r["member_id"] for r in read_csv(p("keys", "members.csv"), ["member_id", "chamber"])}
    unknown = set().union(*(v["members"] for v in fp.values())) - known if fp else set()
    is_con = {key: contested(v["y"], v["n"]) for key, v in fp.items()}
    blocks = [key for key, v in fp.items() if v["block"]]
    block_split = [key for key in blocks if fp[key]["n"] > 0]
    rep.say(
        "Party is NOT available in these files, so nothing here is compared with party.",
        "If correlations are high everywhere (see the baseline), votes mostly follow one overall",
        "divide rather than the topic, and a high within-topic figure says little about the topic.",
        f"Contested = smaller of Y and N is at least {CONTESTED_SHARE:.0%} of Y+N. X and A count as missing.",
        f"A pair of bills needs at least {MIN_SHARED} members voting Y or N on both. Mixed-end bills are",
        "not oriented and are in no pair. End A: Y=+1, N=-1. End B: Y=-1, N=+1.",
        "",
        f"Final passage votes (one per bill and chamber): {len(fp)}, on {len({r for r, _ in fp})} bills. "
        f"Contested: {sum(is_con.values())}.",
        f"Bill-chambers with more than one final passage vote (latest used): {dupes}.",
        f"Block votes among final passage votes: {len(blocks)}; unanimous (no N): "
        f"{len(blocks) - len(block_split)}; with any N: {len(block_split)}; "
        f"contested: {sum(is_con[key] for key in blocks)}.",
        "Unanimous block votes are never contested, so they are in no pair. "
        + ("A block vote that is not unanimous is kept and treated like any other vote."
           if block_split else "No block vote had an N, so none is in any pair."),
        f"Member ids in final passage votes not in members.csv: {len(unknown)}.", "")
    rows, topic_corrs, topic_contested = [], defaultdict(list), {}
    for t in topics:
        in_topic = [b for b in covered if t in cons[b]]
        topic_contested[t] = sum(1 for b in in_topic if any(is_con.get((b, ch)) for ch in "HS"))
        for ch in "HS":
            voted = [b for b in in_topic if (b, ch) in fp]
            con = [b for b in voted if is_con[(b, ch)]]
            usable = [b for b in con if cons[b][t] in ("A", "B")]
            cs, undefined, companions = [], 0, 0
            for a, b in combinations(usable, 2):
                c = corr(orient(fp[(a, ch)]["votes"], cons[a][t]), orient(fp[(b, ch)]["votes"], cons[b][t]))
                if c is None:
                    undefined += 1
                else:
                    cs.append(c)
                    companions += frozenset((a, b)) in comp_pairs
            topic_corrs[t] += cs
            rows.append([t, ch, len(in_topic), len(voted), len(con), len(usable), len(cs),
                         companions, undefined, mean(cs), min(cs) if cs else None])
    rep.table("6_votes_by_topic",
              ["topic", "chamber", "consensus_bills", "with_final_vote", "contested",
               "contested_A_or_B", "pairs", "pairs_that_are_companions", "pairs_skipped",
               "mean_corr", "min_corr"], rows)
    rep.say("", "Baseline: every pair of contested final passage votes in the whole bill set, votes NOT",
            "oriented, any topic or none. Mean of the absolute correlation.")
    rows = []
    for ch in "HS":
        con = sorted(b for (b, c), yes in is_con.items() if c == ch and yes)
        cs = [abs(c) for c in (corr(fp[(a, ch)]["votes"], fp[(b, ch)]["votes"])
                               for a, b in combinations(con, 2)) if c is not None]
        rows.append([ch, len(con), len(cs), mean(cs), min(cs) if cs else None])
    rep.table("6_votes_baseline", ["chamber", "contested_bills", "pairs", "mean_abs_corr", "min_abs_corr"], rows)

    # 7. One-ended topics
    rep.head("7. Topics the proposers marked one-ended")
    rep.say("Tests the idea that an axis with bills at one end is still valid if their votes were contested.")
    rep.table("7_one_ended", ["topic", "consensus_bills", "cons_A", "cons_B", "cons_mixed",
                              "with_contested_final_vote_either_chamber"],
              [[t, sum(n_end[t].values())] + [n_end[t][e] for e in ENDS] + [topic_contested[t]]
               for t in topics if kinds.get(t) == "one-ended"])

    # 8. Summary
    rep.head("8. Summary")
    rows = []
    for t in topics:
        c = n_end[t]
        same, both = end_agree[t]
        rows.append([t, kinds.get(t, "?"), c["A"], c["B"], f"{same}/{both}", topic_contested[t],
                     mean(topic_corrs[t]), status(c["A"], c["B"], c["mixed"], topic_contested[t])])
    rep.table("8_summary", ["topic", "kind", "cons_A", "cons_B", "end_agreement",
                            "contested_votes", "mean_oriented_corr", "suggested_status"], rows)
    rep.say("", "end_agreement = bills given the same end / bills both raters assigned to the topic.",
            "contested_votes = consensus bills with a contested final passage vote in either chamber.",
            "mean_oriented_corr = mean over all pairs in both chambers (section 6).",
            "Rules for suggested_status:")
    rep.say(*("  - " + r for r in RULES))
    rep.say("", f"CSV files written to {args.outdir}")


if __name__ == "__main__":
    main()
