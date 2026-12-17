"""Row 1 checks on the flattened contributions CSV: fill rates, donor spelling variants, recipient keys.

Usage: python3 -I analyze_contributions.py <contrib_csv> <top_donors_out_csv> [N=200]
Also writes the top-N donors (by total amount, grouped on a normalized name) for hand tagging.
"""
import collections as C
import csv
import re
import sys

EMPTYISH = {"", "n/a", "na", "none", "left empty", "not employed", "unemployed", "retired", "self", "self employed",
            "self-employed", "homemaker", "student", "information requested", "requested", "unknown"}
STOP = {"inc", "llc", "llp", "pc", "plc", "corp", "corporation", "co", "company", "the", "of", "and", "pac",
        "political", "action", "committee", "va", "virginia", "fund", "for", "l", "p", "lp", "ltd"}


def norm_org(s):
    words = re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("&", " and ")).split()
    return " ".join(w for w in words if w not in STOP) or " ".join(words)


def donor_key(r):
    if r["is_individual"] == "true":
        first = re.sub(r"[^a-z]", "", r["first"].lower())[:3]
        return "I|" + re.sub(r"[^a-z]", "", r["last_or_org"].lower()) + "|" + first + "|" + r["zip"][:5]
    return "O|" + norm_org(r["last_or_org"])


def display(r):
    if r["is_individual"] == "true":
        return " ".join(x for x in (r["first"], r["middle"], r["last_or_org"], r["suffix"]) if x)
    return r["last_or_org"]


assert norm_org("Dominion Energy, Inc. PAC") == norm_org("DOMINION ENERGY PAC - Virginia") == "dominion energy"


def main(path, out, n=200):
    R = list(csv.DictReader(open(path, encoding="utf-8")))
    for y in sorted({r["sample_year"] for r in R}):
        r = [x for x in R if x["sample_year"] == y]
        ind = [x for x in r if x["is_individual"] == "true"]
        org = [x for x in r if x["is_individual"] != "true"]
        pct = lambda rows, k, s: f"{100 * sum(1 for x in rows if x[k].strip().lower() not in s) / max(1, len(rows)):.1f}%"
        print(f"== {y}: {len(r)} rows, {len({x['report_id'] for x in r})} reports, {len({x['committee_code'] for x in r})} committees, "
              f"${sum(float(x['amount']) for x in r):,.0f}")
        print(f"  individuals {len(ind)}: employer non-blank {pct(ind, 'employer', {''})}, employer informative {pct(ind, 'employer', EMPTYISH)}, "
              f"occupation non-blank {pct(ind, 'occupation_or_business', {''})}, occupation informative {pct(ind, 'occupation_or_business', EMPTYISH)}")
        print(f"  organizations {len(org)}: type-of-business non-blank {pct(org, 'occupation_or_business', {''})}, "
              f"informative {pct(org, 'occupation_or_business', EMPTYISH)}, employer field {pct(org, 'employer', {''})}")
        reps = {x["report_id"]: x for x in r}.values()
        print("  office_sought spellings:", dict(C.Counter(x["office_sought"] for x in reps)))
        print("  district blank on", sum(1 for x in reps if not x["district"]), "of", len(reps), "reports; non-standard district strings:",
              sorted({x["district"] for x in reps if not re.match(r"House Of Delegates - \d+(st|nd|rd|th) District$", x["district"], re.I)}))
        groups = C.defaultdict(lambda: C.Counter())
        biz = C.defaultdict(lambda: C.Counter())
        for x in r:
            groups[donor_key(x)][display(x)] += 1
            biz[donor_key(x)][(x["employer"] + " / " + x["occupation_or_business"]).strip(" /")] += 1
        multi = {k: v for k, v in groups.items() if sum(v.values()) > 1}
        var = {k: v for k, v in multi.items() if len(v) > 1}
        print(f"  donors appearing 2+ times: {len(multi)}; of those with 2+ distinct raw spellings: {len(var)} ({100 * len(var) / max(1, len(multi)):.0f}%)")
        for k, v in sorted(var.items(), key=lambda kv: -len(kv[1]))[:12]:
            print("    ", k, "->", list(v.items())[:6])
        bvar = sorted(((k, v) for k, v in biz.items() if len(v) > 2 and k in multi), key=lambda kv: -len(kv[1]))[:8]
        print("  same donor, differing employer/business text:")
        for k, v in bvar:
            print("    ", k, "->", list(v.items())[:6])

    tot = C.Counter(); names = C.defaultdict(C.Counter); emp = C.defaultdict(C.Counter); meta = {}
    for x in R:
        k = donor_key(x)
        tot[k] += float(x["amount"]); names[k][display(x)] += 1
        emp[k][x["employer"]] += 1; emp[k]  # employer only filled for individuals
        m = meta.setdefault(k, {"biz": C.Counter(), "years": set(), "n": 0, "rcpt": set(), "ind": x["is_individual"], "loc": C.Counter()})
        m["biz"][x["occupation_or_business"]] += 1; m["years"].add(x["sample_year"]); m["n"] += 1
        m["rcpt"].add(x["committee_code"]); m["loc"][x["city"] + " " + x["state"]] += 1
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rank", "donor_name", "name_variants", "is_individual", "employer", "occupation_or_business", "city_state",
                    "total_amount", "n_contributions", "n_recipient_committees", "sample_years"])
        for i, (k, t) in enumerate(tot.most_common(n), 1):
            m = meta[k]
            w.writerow([i, names[k].most_common(1)[0][0], " | ".join(list(names[k])[1:4]) if len(names[k]) > 1 else "", m["ind"],
                        emp[k].most_common(1)[0][0], m["biz"].most_common(1)[0][0], m["loc"].most_common(1)[0][0],
                        f"{t:.2f}", m["n"], len(m["rcpt"]), "+".join(sorted(m["years"]))])
    print("top", n, "donors written; they cover", f"${sum(t for _, t in tot.most_common(n)):,.0f} of ${sum(tot.values()):,.0f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 200)
