"""Extra row 1 checks on flatten_bulk_cf.py output: org dollar share, generic business text, committee-scoped contact IDs,
large-contribution-report overlap, biggest filers. Also writes a trimmed sample (every k-th row, at most N rows).

Usage: python3 -I bulk_cf_extra.py <flat.csv> [<sample_out.csv> [N=4000]]
"""
import collections as C
import csv
import re
import sys

EMPTYISH = {"", "n/a", "na", "none", "left empty", "not employed", "unemployed", "retired", "self", "self employed",
            "self-employed", "homemaker", "student", "information requested", "requested", "unknown"}  # same as analyze_contributions.py
GENERIC = {"pac", "political action committee", "campaign committee", "political committee", "committee", "campaign",
           "candidate committee", "political campaign", "political party", "political organization", "political"}


def amt(x):
    try:
        return float(x["amount"])
    except ValueError:
        return 0.0


def main(path, out=None, n=4000):
    R = list(csv.DictReader(open(path, encoding="utf-8", newline="")))
    ind = [x for x in R if x["is_individual"] == "true"]
    org = [x for x in R if x["is_individual"] != "true"]
    tot = sum(map(amt, R))
    pct = lambda rows, k, s: f"{100 * sum(1 for x in rows if x[k].strip().lower() not in s) / max(1, len(rows)):.1f}%"
    print(f"{path}: {len(R)} lines, {len({x['committee_code'] for x in R})} committees, ${tot:,.0f}")
    print(f"  individuals {len(ind)}: employer non-blank {pct(ind, 'employer', {''})}, informative {pct(ind, 'employer', EMPTYISH)}; "
          f"occupation non-blank {pct(ind, 'occupation_or_business', {''})}, informative {pct(ind, 'occupation_or_business', EMPTYISH)}")
    gen = sum(1 for x in org if re.sub(r"[^a-z ]", "", x["occupation_or_business"].lower()).strip() in GENERIC)
    print(f"  organizations {len(org)}: business non-blank {pct(org, 'occupation_or_business', {''})}, generic word only {100 * gen / max(1, len(org)):.1f}%; "
          f"share of dollars from organizations {100 * sum(map(amt, org)) / max(tot, 1):.1f}%")
    print("  lines by filing type:", dict(C.Counter(x["filing_type"] for x in R)))
    reg = {(x["committee_code"], x["committee_contact_id"], x["date"], x["amount"]) for x in R if x["filing_type"] == "Report"}
    lcr = [x for x in R if x["filing_type"] == "Large Contribution Report"]
    print(f"  large-contribution-report lines also present in a regular report in this extract: "
          f"{sum((x['committee_code'], x['committee_contact_id'], x['date'], x['amount']) in reg for x in lcr)} of {len(lcr)}")
    com, nam = C.defaultdict(set), C.defaultdict(set)
    for x in R:
        com[x["committee_contact_id"]].add(x["committee_code"])
        nam[x["committee_contact_id"]].add((x["first"].lower().strip(), x["last_or_org"].lower().strip()))
    print(f"  contact IDs {len(com)}: used by 2+ committees {sum(len(v) > 1 for v in com.values())}, carrying 2+ names {sum(len(v) > 1 for v in nam.values())}")
    ids = C.defaultdict(set)
    for x in org:
        ids[x["last_or_org"].lower().strip()].add(x["committee_contact_id"])
    multi = sorted(ids.items(), key=lambda kv: -len(kv[1]))[:5]
    print("  organization names (exact, case-folded) with the most contact IDs:", [(k, len(v)) for k, v in multi])
    print("  biggest filers by lines:", C.Counter(x["committee_name"] for x in R).most_common(5))
    print("  amended share of lines:", f"{100 * sum(x['is_amendment'] == 'true' for x in R) / max(1, len(R)):.1f}%",
          "| unparseable amounts:", sum(1 for x in R if not re.fullmatch(r"-?\d*\.?\d+", x["amount"])),
          "| negative amounts:", sum(amt(x) < 0 for x in R), "| date formats:", dict(C.Counter(re.sub(r"\d", "9", x["date"]) for x in R).most_common(3)))
    if out:
        k = max(1, -(-len(R) // n))
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(R[0]))
            w.writeheader()
            w.writerows(R[::k])
        print(f"  wrote every {k}th row to {out}")


if __name__ == "__main__":
    main(sys.argv[1], *(sys.argv[2:3]), *(int(a) for a in sys.argv[3:4]))
