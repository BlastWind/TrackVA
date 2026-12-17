"""Checks on a 2026-format LIS CSV session that lis_csv_analysis.py does not cover: failed vs carried-over,
summaries coverage, roster columns, member/committee ids against 2024, scorecard bill numbers.
Usage: python3 -I lis_2026_checks.py <2026 bills dir> <2026 rosters dir> <2024_Bills.csv> <2024 rosters dir> <scorecard.csv>..."""
import collections, csv, html, re, sys

d26, r26, bills24, r24, *cards = sys.argv[1:]
rd = lambda p: list(csv.reader(open(p, encoding="utf-8-sig", errors="replace", newline="")))
tab = lambda p: (lambda rows: [dict(zip([h.strip() for h in rows[0]], [c.strip() for c in r])) for r in rows[1:]])(rd(p))
C = collections.Counter

bills = tab(d26 + "/Bills.csv")
hb = [b for b in bills if re.match(r"[HS]B\d", b["Bill_id"])]
hist = collections.defaultdict(list)
for r in rd(d26 + "/History.csv")[1:]:
    hist[r[0].strip()].append(r)
print("== Bills:", len(bills), "measures;", len(hb), "HB/SB;", dict(C(re.match(r"[A-Z]+", b["Bill_id"]).group() for b in bills)))
print("HB/SB by (Failed, Carried_over, Passed):", dict(C((b["Failed"], b["Carried_over"], b["Passed"]) for b in hb)))
norm = lambda s: re.sub(r" \(.*| (in|from|by) (Committee )?[A-Z].*|\d+", "", s)[:45]
for label, f, c in (("failed, not carried over", "Y", "N"), ("failed AND carried over", "Y", "Y")):
    grp = [b for b in hb if b["Failed"] == f and b["Carried_over"] == c]
    print(f"-- {label}: {len(grp)}")
    print("   Bills.csv last action (by Last_actid chamber):", C(norm(b["Last_house_action"] if b["Last_actid"].startswith("H") else b["Last_senate_action"]) for b in grp).most_common(12))
    print("   Last_actid code (last 2 chars):", C(b["Last_actid"][0] + "xx" + b["Last_actid"][3:] for b in grp).most_common(12))
    print("   final History.csv line:", C(norm(hist[b["Bill_id"]][-1][2]) if hist[b["Bill_id"]] else "(no history)" for b in grp).most_common(14))
print("History refid on referral/assignment/left-in lines:", dict(C((re.match(r"[HS] (Referred to|Rereferred to|Assigned|Left in)", r[2]).group(1), re.sub(r"\d", "#", r[3].strip()) or "blank")
      for rs in hist.values() for r in rs if re.match(r"[HS] (Referred to|Rereferred to|Assigned|Left in)", r[2]))))

print("\n== Summaries")
sm = tab(d26 + "/Summaries.csv")
key = lambda s: re.sub(r"^([A-Z]+)0*", r"\1", s)
have = {key(s["SUM_BILNO"]) for s in sm}
ids = {b["Bill_id"] for b in bills}
print(len(sm), "rows;", len(have), "distinct measures; types:", dict(C(s["SUMMARY_TYPE"] for s in sm)))
print("measures in Bills.csv without a summary:", len(ids - have), sorted(ids - have)[:10], "| summaries with no Bills row:", len(have - ids))
print("empty summary text:", sum(1 for s in sm if not s["SUMMARY_TEXT"]), "| empty Bill_description:", sum(1 for b in bills if not b["Bill_description"]))

print("\n== Rosters: columns 2024 vs 2026")
import os
for f in sorted(set(os.listdir(r24)) | set(os.listdir(r26))):
    h = lambda d: (rd(os.path.join(d, f))[0], len(rd(os.path.join(d, f))) - 1) if os.path.exists(os.path.join(d, f)) else None
    print(" ", f, "| 2024:", h(r24), "| 2026:", h(r26))
nosuf = lambda n: re.sub(r",? (Jr|Sr|II|III|IV)\.?$", "", n.strip())
sur = lambda n: re.sub(r"[^a-z]", "", (nosuf(n).split(",")[0] if "," in nosuf(n) else nosuf(n).split()[-1]).lower())
m24 = {m["MBR_MBRNO"]: m["MBR_NAME"] for m in tab(r24 + "/Members.csv")}
m26 = {m["MBR_MBRNO"]: m["MBR_NAME"] for m in tab(r26 + "/Members.csv")}
both = set(m24) & set(m26)
diff = [(k, m24[k], m26[k]) for k in sorted(both) if sur(m24[k]) != sur(m26[k])]
print(f"Members: 2024 {len(m24)}, 2026 {len(m26)}, ids in both {len(both)}, same surname {len(both) - len(diff)}; differing:", diff)
by24 = collections.defaultdict(list)
for k, v in m24.items():
    by24[sur(v)].append((k, v))
print("same surname, different id (check by hand; may be different people):", [(o, k, m26[k]) for k in sorted(set(m26) - both) for o in by24.get(sur(m26[k]), []) if o[0] not in m26 or o[0][0] != k[0]])
c24 = {c["COM_COMNO"]: c["COM_NAME"] for c in tab(r24 + "/Committees.csv")}
c26 = {c["COM_COMNO"]: c["COM_NAME"] for c in tab(r26 + "/Committees.csv")}
print(f"Committees: 2024 {len(c24)}, 2026 {len(c26)}, same id and name {sum(1 for k in c24 if c26.get(k) == c24[k])}; changed:", [(k, c24.get(k), c26.get(k)) for k in sorted(set(c24) | set(c26)) if c24.get(k) != c26.get(k)])
p24 = {b["Bill_id"]: b for b in tab(bills24)}
print("Patron_id format 2024 vs 2026:", p24["HB1"]["Patron_id"], p24["HB1"]["Patron_name"], "|", bills[0]["Patron_id"], bills[0]["Patron_name"])
print("Sponsors PATRON_TYPE 2026:", dict(C(re.sub(r'^.*"(\d+)"\s*-?\s*', r"\1 ", ",".join(r[3:])).strip() for r in rd(r26 + "/Sponsors.csv")[1:])))

print("\n== Scorecard bill numbers against 2026 Bills.csv / Summaries.csv")
title = {b["Bill_id"]: b["Bill_description"] for b in bills}
intro = {key(s["SUM_BILNO"]): re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s["SUMMARY_TEXT"])))[:110] for s in reversed(sm)}
for p in cards:
    rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
    nums = [re.sub(r"\s+", "", r["bill_number"]) for r in rows]
    print(os.path.basename(p), "rows", len(rows), "| found in Bills.csv:", sum(1 for n in nums if n in title), "| missing:", [n for n in nums if n not in title])
    for r, n in zip(rows, nums):
        print(f"  {n:7s} scorecard: {r['group_description'][:70]!r}\n          LIS title: {title.get(n, 'NOT FOUND')[:100]!r}\n          LIS summary: {intro.get(n, '')!r}")
