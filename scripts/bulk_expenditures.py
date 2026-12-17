"""Expenditure checks on 2012+ bulk campaign-finance folders (Report.csv + ScheduleD.csv), House/Senate candidate committees.
Prints fill rates, payee spelling, transfers to other committees, a reconciliation against receivers' Schedule A,
spending by category (our own keyword classification, not the Department's) and amendment effects.

Usage: python3 -I bulk_expenditures.py <raw_dir> <flat_all.csv from flatten_bulk_cf.py> <sample_out.csv> <folder> [<folder> ...]
The sample drops street addresses and the authorizing person's name.
"""
import collections as C
import csv
import datetime as D
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I drops the script dir; scripts/ is ours, data dirs are not
from analyze_contributions import display, donor_key, norm_org  # noqa: E402
from flatten_bulk_cf import GA, latest, read  # noqa: E402

VAGUE = {"", "n/a", "na", "none", "expense", "expenses", "campaign expense", "campaign expenses", "misc", "miscellaneous",
         "other", "payment", "reimbursement", "reimbursements", "services", "service", "campaign", "various", "see memo",
         "invoice", "bill", "purchase", "supplies", "fee", "fees", "check", "debit", "expenditure", "operating expense"}
# A payee name that reads as a political committee. Used only when the name does not match a committee that files.
POL = re.compile(r"\b(pac|committee|caucus|for (delegate|senate|virginia|va|governor|congress|supervisor|mayor|council|sheriff|"
                 r"attorney general|lt\.? governor|lieutenant governor|school board|house|change|all)|friends of|republicans?|"
                 r"democrats?|democratic|gop|victory fund|leadership fund|political)\b", re.I)
# First match wins. Our own list; order matters (fees before media so "ActBlue fee" is a fee, refunds before everything).
CATS = [
    ("refunds of contributions", r"refund|return(ed)? (of )?contribution|returned check"),
    ("fees (bank, card, processing)", r"\bfees?\b|processing|merchant|bank|service charge|actblue|winred|anedot|credit card|transaction"),
    ("staff and payroll", r"salar|payroll|wages?|staff|stipend|canvass|field (work|organiz|staff)|intern\b|health insurance|"
                          r"campaign manager|organizer|employee|withholding|contract labor|campaign work|contractor|compensation|\btax(es)?\b|door ?knock"),
    ("mail and printing", r"mail|print|postage|post ?cards?|signs?\b|literature|fl[iy]ers?|palm ?cards?|stamps|\blit\b|banners?|brochure|walk cards?|door ?hangers?|stickers|materials"),
    ("media buys and advertising", r"media|advertis|\bads?\b|\btv\b|television|radio|digital|cable|broadcast|billboard|newspaper|"
                                   r"facebook|google|commercial|video|production|texting|text messag|phone ?bank|robo ?call|calls\b|placement|marketing|\bsms\b|\btext\b|paid communication|photograph|film"),
    ("consultants and professional services", r"consult|strateg|poll(ing|s)?\b|research|legal|attorney|account(ing|ant)|compliance|"
                                              r"professional|treasur|bookkeep|management|fundraising (services|consult)|surveys?\b|retainer|financial services"),
    ("fundraising and events", r"event|fundrais|cater|venue|reception|tickets?|sponsor|golf|banquet|gala|dinner (ticket|event)|booth|"
                               r"parade|festival|table\b"),
    ("meals and food", r"meals?\b|food|lunch|dinner|breakfast|restaurant|coffee|refreshment|pizza|snacks|beverage"),
    ("travel and lodging", r"travel|mileage|\bgas\b|fuel|hotel|lodging|airfare|flight|parking|uber|lyft|tolls?\b|rental car|car rental|"
                           r"transportation|vehicle"),
    ("office, rent and technology", r"rent\b|office|suppl|software|web|phone|internet|utilit|subscription|data\b|voter file|\bvan\b|"
                                    r"ngp|equipment|computer|storage|insurance|email|domain|hosting|database|technology|dues|membership"),
    ("donations and gifts (recipient not a political committee)", r"donat|contribut|gift|charit|flowers|scholarship|transfer|support"),
]
CATS = [(n, re.compile(p, re.I)) for n, p in CATS]
POLCAT = "transfers to other political committees"


def category(purpose, is_committee):
    """Our classification of one line from its purpose text; committee payees are transfers unless the text says fee/refund."""
    for name, rx in CATS[:2]:
        if rx.search(purpose):
            return name
    if is_committee:
        return POLCAT
    for name, rx in CATS[2:]:
        if rx.search(purpose):
            return name
    return "not categorized"


def day(s):
    """Dates come as MM/DD/YYYY or YYYY-MM-DD[ time]. Return a date or None."""
    for f, n in (("%m/%d/%Y", 10), ("%Y-%m-%d", 10)):
        try:
            return D.datetime.strptime(s.strip()[:n], f).date()
        except ValueError:
            pass
    return None


def amt(s):
    try:
        return float(s)
    except ValueError:
        return 0.0


assert category("ActBlue processing fee", True) == "fees (bank, card, processing)"
assert category("Contribution", True) == POLCAT and category("Contribution", False).startswith("donations")
assert category("Yard signs", False) == "mail and printing" and category("xyzzy", False) == "not categorized"
assert day("06/07/2024") == day("2024-06-07 00:00:00") == D.date(2024, 6, 7) and day("") is None
assert POL.search("Bill Smith for Delegate") and POL.search("House Democratic Caucus") and not POL.search("Party City")


def main(raw, flat_all, out, folders):
    reports = {}
    for fo in folders:
        for r in read(f"{raw}/{fo}/Report.csv"):
            if r and r["ReportId"].isdigit() and r["AmendmentCount"].isdigit():
                reports[r["ReportId"]] = r
    keep = {r["ReportId"] for r in latest(reports.values()).values()}
    is_ga = lambda r: r["CommitteeType"].startswith("Candidate") and bool(GA.search(r["OfficeSought"]) or r["IsGeneralAssembly"] == "True")
    by_name = C.defaultdict(set)  # normalized committee name -> committee codes that file in these folders
    for r in reports.values():
        by_name[norm_org(r["CommitteeName"])].add(r["CommitteeCode"])
    ctype = {r["CommitteeCode"]: r["CommitteeType"] for r in reports.values()}

    n, L, head = C.Counter(), [], None
    for fo in folders:
        for d in read(f"{raw}/{fo}/ScheduleD.csv"):
            if d is None:
                n["unparseable rows"] += 1
                continue
            head = head or list(d)
            n["rows read"] += 1
            r = reports.get(d["ReportId"])
            if r is None:
                n["no report header"] += 1
                continue
            g = is_ga(r)
            n["rows, House/Senate (all versions)"] += g
            if d["ReportId"] not in keep:
                n["rows in superseded versions"] += 1
                n["rows in superseded versions, House/Senate"] += g
                continue
            n["rows kept"] += 1
            if g:
                d["_r"], d["_fo"] = r, fo
                L.append(d)
    print("ScheduleD columns:", head)
    for k, v in n.items():
        print(f"  {k}: {v}")
    if n["rows, House/Senate (all versions)"]:
        print(f"  House/Senate: superseded share of rows {100 * n['rows in superseded versions, House/Senate'] / n['rows, House/Senate (all versions)']:.1f}%")

    tot = sum(amt(d["Amount"]) for d in L)
    N = max(1, len(L))
    pc = lambda k: f"{100 * k / N:.1f}%"
    print(f"House/Senate candidate committees, latest versions: {len(L)} lines, {len({d['_r']['CommitteeCode'] for d in L})} committees, ${tot:,.0f}")
    print("  lines by filing type:", dict(C.Counter(d["_r"]["FilingType"] for d in L)))
    print("  kept lines in amended reports:", pc(sum(d["_r"]["IsAmendment"] == "True" for d in L)))
    for k in ("LastOrCompanyName", "City", "StateCode", "ZipCode", "AddressLine1", "TransactionDate", "Amount", "AuthorizingName",
              "ItemOrService", "CommitteeContactId", "ScheduleId"):
        print(f"  {k} non-blank: {pc(sum(bool(d[k].strip()) for d in L))}")
    print("  unparseable dates:", sum(day(d["TransactionDate"]) is None for d in L), "| unparseable amounts:",
          sum(not re.fullmatch(r"-?\d*\.?\d+", d["Amount"]) for d in L), "| negative:", sum(amt(d["Amount"]) < 0 for d in L),
          "| zero:", sum(amt(d["Amount"]) == 0 for d in L), "| payee is individual:", pc(sum(d["IsIndividual"] == "True" for d in L)))
    outside = sum(1 for d in L if (t := day(d["TransactionDate"])) and (s := day(d["_r"]["StartDate"])) and (e := day(d["_r"]["EndDate"])) and not s <= t <= e)
    print("  dates outside the report period:", pc(outside))

    # purpose text
    P = C.Counter(re.sub(r"\s+", " ", d["ItemOrService"].strip().lower()) for d in L)
    vague = lambda p: re.sub(r"[^a-z/ ]", "", p).strip() in VAGUE
    vl = [d for d in L if vague(re.sub(r"\s+", " ", d["ItemOrService"].strip().lower()))]
    print(f"  purpose: {len(P)} distinct values (case-folded) -> free text; longest {max(map(len, P))} chars; uninformative (blank or one generic word) "
          f"{pc(len(vl))} of lines, {100 * sum(amt(d['Amount']) for d in vl) / max(tot, 1):.1f}% of dollars")
    print("  most common purposes:", P.most_common(25))

    # payee IDs and spelling (same grouping key as the donor-spelling measure)
    for d in L:
        d.update(is_individual=d["IsIndividual"].lower(), first=d["FirstName"], middle=d["MiddleName"], last_or_org=d["LastOrCompanyName"],
                 suffix=d["Suffix"], zip=d["ZipCode"])
    com = C.defaultdict(set)
    for d in L:
        if d["CommitteeContactId"]:
            com[d["CommitteeContactId"]].add(d["_r"]["CommitteeCode"])
    print(f"  contact IDs {len(com)}: used by 2+ committees {sum(len(v) > 1 for v in com.values())}")
    groups = C.defaultdict(C.Counter)
    ids = C.defaultdict(set)
    for d in L:
        groups[donor_key(d)][display(d)] += 1
        ids[donor_key(d)].add(d["CommitteeContactId"])
    multi = {k: v for k, v in groups.items() if sum(v.values()) > 1}
    var = {k: v for k, v in multi.items() if len(v) > 1}
    print(f"  payees appearing 2+ times: {len(multi)}; with 2+ raw spellings: {len(var)} ({100 * len(var) / max(1, len(multi)):.0f}%)")
    for k, v in sorted((kv for kv in var.items() if kv[0].startswith("O|")), key=lambda kv: -len(kv[1]))[:8]:
        print("    ", k, "->", len(v), "spellings,", len(ids[k]), "contact IDs, e.g.", list(v)[:5])

    # transfers to political committees
    for d in L:
        codes = by_name.get(norm_org(d["LastOrCompanyName"]), set()) if d["IsIndividual"] != "True" else set()
        d["_codes"] = codes
        d["_pol"] = "name matches a filing committee" if codes else ("name reads as a political committee" if d["IsIndividual"] != "True" and POL.search(d["LastOrCompanyName"]) else "")
        d["_cat"] = category(d["ItemOrService"], bool(d["_pol"]))
    for lab in ("name matches a filing committee", "name reads as a political committee"):
        x = [d for d in L if d["_pol"] == lab]
        print(f"  payee {lab}: {len(x)} lines, ${sum(amt(d['Amount']) for d in x):,.0f} ({100 * sum(amt(d['Amount']) for d in x) / max(tot, 1):.1f}% of dollars)")
    m = [d for d in L if d["_codes"]]
    print("    matched payees by receiving committee type ($):",
          {k: round(v) for k, v in C.Counter({t: 0 for t in ()}).items()} or
          dict(sorted(((t, round(sum(amt(d["Amount"]) for d in m if ctype[sorted(d["_codes"])[0]] == t))) for t in {ctype[sorted(d["_codes"])[0]] for d in m}), key=lambda kv: -kv[1])))
    print("    matched names that map to 2+ committee codes:", sum(len(d["_codes"]) > 1 for d in m), "lines")
    print("    purposes on political-committee payees:", C.Counter(re.sub(r"\s+", " ", d["ItemOrService"].strip().lower()) for d in L if d["_pol"]).most_common(12))
    print("    top political payees by dollars (normalized name, $, lines, spellings):")
    pp = C.defaultdict(list)
    for d in L:
        if d["_cat"] == POLCAT:
            pp[norm_org(d["LastOrCompanyName"])].append(d)
    for k, v in sorted(pp.items(), key=lambda kv: -sum(amt(d["Amount"]) for d in kv[1]))[:12]:
        print(f"      {k}: ${sum(amt(d['Amount']) for d in v):,.0f}, {len(v)}, {len({d['LastOrCompanyName'] for d in v})}")

    # categories
    cat = C.Counter(); cn = C.Counter()
    for d in L:
        cat[d["_cat"]] += amt(d["Amount"]); cn[d["_cat"]] += 1
    print("  spending by category (our classification):")
    for k, v in cat.most_common():
        print(f"    {k}: ${v:,.0f} ({100 * v / max(tot, 1):.1f}%), {cn[k]} lines")
    unc = C.Counter()
    for d in L:
        if d["_cat"] == "not categorized":
            unc[re.sub(r"\s+", " ", d["ItemOrService"].strip().lower())] += amt(d["Amount"])
    print("    largest uncategorized purposes ($):", [(k, round(v)) for k, v in unc.most_common(30)])

    # reconciliation: does the receiver's Schedule A show the transfer?
    A = C.defaultdict(list)
    with open(flat_all, encoding="utf-8", newline="") as f:
        for a in csv.DictReader(f):
            A[a["committee_code"]].append((amt(a["amount"]), day(a["date"]), a["last_or_org"], a["report_id"]))
    cover = C.defaultdict(list)
    for rid in keep:
        r = reports[rid]
        if r["FilingType"] == "Report" and day(r["StartDate"]) and day(r["EndDate"]):
            cover[r["CommitteeCode"]].append((day(r["StartDate"]), day(r["EndDate"])))
    res, shown = C.Counter(), []
    elig = sorted((d for d in L if d["_cat"] == POLCAT and len(d["_codes"]) == 1 and amt(d["Amount"]) > 100 and day(d["TransactionDate"])),
                  key=lambda d: int(d["ScheduleDId"]))
    for d in elig:
        rc, a, t = next(iter(d["_codes"])), amt(d["Amount"]), day(d["TransactionDate"])
        if not any(s <= t <= e for s, e in cover[rc]):
            res["receiver has no regular report covering the date in these folders (not checkable)"] += 1
            continue
        giver = {norm_org(d["_r"]["CommitteeName"])}
        last = re.sub(r"[^a-z ]", "", d["_r"]["CandidateName"].lower()).split()
        last = [w for w in last if w not in ("jr", "sr", "ii", "iii", "iv")][-1:] or ["\0"]
        cand = [x for x in A[rc] if abs(x[0] - a) < 0.005 and x[1] and abs((x[1] - t).days) <= 45
                and (norm_org(x[2]) in giver or last[0] in x[2].lower())]
        if any(x[1] == t for x in cand):
            v = "found: name, amount, same date"
        elif cand:
            v = "found: name, amount, date differs (within 45 days)"
        elif any(norm_org(x[2]) in giver or last[0] in x[2].lower() for x in A[rc]):
            v = "receiver lists this giver, but no line with this amount near this date"
        else:
            v = "receiver's Schedule A has no line from this giver"
        res[v] += 1
        best = min(cand, key=lambda x: abs((x[1] - t).days)) if cand else None
        shown.append((d["ScheduleDId"], d["_r"]["CommitteeCode"], rc, d["TransactionDate"], d["Amount"], v,
                      (str(best[1]), best[2], best[3]) if best else ""))
    print(f"  reconciliation, all {len(elig)} transfers over $100 to a payee whose name matches exactly one filing committee:")
    for k, v in res.most_common():
        print(f"    {k}: {v}")
    print("    every k-th checkable transfer (ScheduleDId, giver, receiver, date, amount, result, receiver's line: date, name as typed, ReportId):")
    for s in shown[::max(1, len(shown) // 10)][:10]:
        print("     ", s)
    dd = [abs((day(s[6][0]) - day(s[3])).days) for s in shown if s[6] and s[5].startswith("found: name, amount, date differs")]
    if dd:
        print("    date differences in days when the date differs: median", sorted(dd)[len(dd) // 2], "max", max(dd))

    cols = ["sample_year", "folder", "schedule_d_id", "report_id", "report_uid", "committee_code", "committee_name", "candidate_name", "party",
            "office_sought", "district", "period_start", "period_end", "filing_type", "is_amendment", "amendment_count", "committee_contact_id",
            "payee_is_individual", "payee_first", "payee_middle", "payee_last_or_org", "payee_city", "payee_state", "payee_zip", "date",
            "amount", "item_or_service", "our_category", "our_payee_committee_test", "our_payee_committee_code"]
    k = max(1, -(-len(L) // 4000))
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for d in L[::k]:
            r = d["_r"]
            w.writerow([d["_fo"][:4], d["_fo"], d["ScheduleDId"], r["ReportId"], r["ReportUID"], r["CommitteeCode"], r["CommitteeName"],
                        r["CandidateName"], r["Party"], r["OfficeSought"], r["District"], r["StartDate"][:10], r["EndDate"][:10], r["FilingType"],
                        r["IsAmendment"].lower(), r["AmendmentCount"], d["CommitteeContactId"], d["IsIndividual"].lower(), d["FirstName"],
                        d["MiddleName"], d["LastOrCompanyName"], d["City"], d["StateCode"], d["ZipCode"], d["TransactionDate"], d["Amount"],
                        d["ItemOrService"], d["_cat"], d["_pol"], "|".join(sorted(d["_codes"]))])
    print(f"  wrote every {k}th line ({len(L[::k])}) to {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
