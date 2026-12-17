"""Row 3 + Row 4 analysis over one session of LIS bulk CSVs.
Usage: python3 -I lis_csv_analysis.py <csv_dir> <out_dir_votes> <out_dir_history>
Reads History.csv, Vote.csv, Bills.csv. Prints counts; writes small sample CSVs."""
import collections, csv, os, re, sys

src, out_votes, out_hist = sys.argv[1:4]
rd = lambda name: list(csv.reader(open(os.path.join(src, name), encoding="latin-1", newline="")))

hist = [r for r in rd("History.csv")[1:] if len(r) >= 4]
votes = {r[0].strip(): r[1:] for r in rd("Vote.csv") if r}
bills_raw = rd("Bills.csv")
hdr, bills = [h.strip() for h in bills_raw[0]], [dict(zip([h.strip() for h in bills_raw[0]], r)) for r in bills_raw[1:]]

# Committee-stage actions, recognised from the free-text description (there is no action-code column in History.csv).
ACTIONS = [
    ("sub_recommend", r"^[HS] Subcommittee (recommends|failed to recommend)"),
    ("reported", r"^[HS] (Reported from|Reported with|Reported$)"),
    ("failed_to_report", r"^[HS] Failed to report"),
    ("pbi", r"^[HS] Passed by indefinitely"),
    ("tabled", r"^[HS] (Tabled in|Laid on the table in|Motion to .*table)"),
    ("continued", r"^[HS] Continued to"),
    ("left_in", r"^[HS] Left in"),
    ("stricken", r"^[HS] Stricken (from docket by|at request of [Pp]atron in)"),
    ("incorporated", r"^[HS] Incorporated by|^[HS] Incorporates"),
    ("rereferred_from", r"^[HS] Rereferred from"),
]
def classify(desc):
    for name, pat in ACTIONS:
        if re.search(pat, desc):
            return name
    return None

def level(refid, desc):
    # 2024 ids: H14V0011 / H1404V0002; 2026 ids: H14V2610048 / H14003V2610048 / S2V1869
    m = re.match(r"^[HS](\d{1,2})(\d{2,3})?V", refid)
    if m:
        return "subcommittee" if m.group(2) else "committee"
    return "subcommittee" if "Subcommittee" in desc else "committee"

tally = collections.Counter()
examples = {}
for bill, date, desc, ref in hist:
    a = classify(desc)
    if not a or a == "incorporated":
        continue
    ref = ref.strip()
    named = ref in votes and len(votes[ref]) >= 2
    has_tally = bool(re.search(r"\(\d+-Y \d+-N", desc))
    kind = "named_roll_call" if named else ("tally_only_no_names" if has_tally else ("voice_vote" if "voice vote" in desc else "no_vote_recorded"))
    key = (desc[0], level(ref, desc), a, kind)
    tally[key] += 1
    examples.setdefault(key, (bill, date, desc, ref))

print("== Row 3: committee-stage actions in History.csv, by chamber / level / action / how recorded")
for key in sorted(tally):
    print(f"{tally[key]:5d}  {' / '.join(key)}   e.g. {examples[key]}")
for ch in "HS":
    for lv in ("committee", "subcommittee"):
        tot = sum(n for k, n in tally.items() if k[0] == ch and k[1] == lv)
        nm = sum(n for k, n in tally.items() if k[0] == ch and k[1] == lv and k[3] == "named_roll_call")
        # left_in is an automatic end-of-session disposition, never a vote; report with and without it
        tot2 = sum(n for k, n in tally.items() if k[0] == ch and k[1] == lv and k[2] != "left_in")
        print(f"SUMMARY {ch} {lv}: {nm}/{tot} actions have a named roll call ({nm}/{tot2} excluding 'Left in')")

vote_ids = collections.Counter(re.sub(r"V\d+$", "", v)[:1] + ("_sub" if re.match(r"^[HS]\d{4,5}V", v) else "_com" if re.match(r"^[HS]\d{1,2}V", v) else "_floor") for v in votes)
print("Vote.csv roll calls by type:", dict(vote_ids))
print("Vote.csv vote codes:", collections.Counter(c for v in votes.values() for c in v[1::2]))

# ---- Row 4: dead bills. Structured (Bills.csv) vs free text (History.csv)
dead = [b for b in bills if b.get("Failed", "").strip() == "Y" and re.match(r"^[HS]B", b["Bill_id"])]
print(f"\n== Row 4: {len(bills)} measures, {sum(1 for b in bills if re.match(r'^[HS]B', b['Bill_id']))} bills (HB/SB); Failed=Y bills: {len(dead)}; Carried_over=Y: {sum(1 for b in bills if b.get('Carried_over','').strip()=='Y')}")
by_bill = collections.defaultdict(list)
for r in hist:
    by_bill[r[0].strip()].append(r)
how = collections.Counter()
last_sub = collections.Counter()
rows_out = []
for b in dead + [b for b in bills if b.get("Carried_over", "").strip() == "Y" and re.match(r"^[HS]B", b["Bill_id"])]:
    h = by_bill.get(b["Bill_id"].strip(), [])
    last = h[-1] if h else ["", "", "", ""]
    a = classify(last[2]) or "other:" + re.sub(r"\d+", "#", last[2])[:40]
    how[(("failed" if b["Failed"].strip() == "Y" else "carried_over"), a)] += 1
    # was the last committee-stage action a subcommittee one, and is the subcommittee named anywhere structured?
    subs = [r for r in h if "Subcommittee" in r[2] or " sub:" in r[2]]
    last_sub["had_subcommittee_line" if subs else "no_subcommittee_line"] += 1
    rows_out.append([b["Bill_id"].strip(), b["Failed"], b["Carried_over"], b["Last_house_committee_id"], b["Last_house_action"], b["Last_house_action_date"],
                     b["Last_senate_committee_id"], b["Last_senate_action"], b["Last_senate_action_date"], b.get("Last_actid", ""), last[1], last[2], last[3],
                     " || ".join(r[2] for r in subs)])
for k, n in how.most_common(40):
    print(f"{n:5d}  {k}")
print("dead/carried bills with any subcommittee history line:", dict(last_sub))
print("Last_actid values on Failed bills:", collections.Counter(b.get("Last_actid", "").strip()[:4] for b in dead).most_common(15))

# Last_actid = committee id (3 chars) + 2-digit action code: tabulate code -> wording
codes = collections.defaultdict(collections.Counter)
for b in bills:
    aid = b.get("Last_actid", "").strip()
    last = b["Last_house_action"] if aid.startswith("H") else b["Last_senate_action"]
    if len(aid) == 5 and aid[1:3].isdigit():
        codes[aid[3:]][re.sub(r" (in|from|by|to \d+ in) [A-Z].*| \(.*", "", last)[:45]] += 1
print("Last_actid action codes (last 2 chars) -> wording of last action:")
for c in sorted(codes):
    print("  ", c, dict(codes[c].most_common(3)))
# Dead House bills 'Left in' committee: did a subcommittee vote with names precede it?
li = collections.Counter()
for b in dead:
    h = by_bill.get(b["Bill_id"].strip(), [])
    if h and classify(h[-1][2]) == "left_in":
        subrec = [r for r in h if r[2].startswith(h[-1][2][0] + " Subcommittee")]
        assigned = any(" sub:" in r[2] for r in h)
        li[(h[-1][2][0], "sub recommendation with named roll call" if any(r[3].strip() in votes for r in subrec) else
            "sub recommendation, no names" if subrec else "assigned to sub, no action recorded" if assigned else "never assigned to a subcommittee")] += 1
print("Failed bills whose last line is 'Left in <committee>':", dict(li))
print("Senate 'Assigned ... sub:' lines:", sum(1 for r in hist if re.match(r"^S Assigned .*sub:", r[2])), "| Senate 'Subcommittee recommends' lines:", sum(1 for r in hist if r[2].startswith("S Subcommittee")))
os.makedirs(out_hist, exist_ok=True); os.makedirs(out_votes, exist_ok=True)
w = csv.writer(open(os.path.join(out_hist, "dead_bills_structured_vs_history.csv"), "w", newline=""))
w.writerow(["Bill_id", "Failed", "Carried_over", "Last_house_committee_id", "Last_house_action", "Last_house_action_date", "Last_senate_committee_id",
            "Last_senate_action", "Last_senate_action_date", "Last_actid", "final_history_date", "final_history_description", "final_history_refid", "subcommittee_history_lines"])
w.writerows(rows_out)
# full history for the first 40 dead bills (every 20th, to spread across committees)
pick = {b["Bill_id"].strip() for b in dead[::max(1, len(dead) // 40)][:40]}
w = csv.writer(open(os.path.join(out_hist, "history_sample_40_dead_bills.csv"), "w", newline=""))
w.writerow(["Bill_id", "History_date", "History_description", "History_refid"])
w.writerows(r for r in hist if r[0].strip() in pick)
# committee-stage action rows with how they were recorded
w = csv.writer(open(os.path.join(out_votes, "committee_stage_actions.csv"), "w", newline=""))
w.writerow(["Bill_id", "History_date", "History_description", "History_refid", "chamber", "level", "action", "recorded_as"])
for bill, date, desc, ref in hist:
    a = classify(desc)
    if a and a != "incorporated":
        ref = ref.strip()
        named = ref in votes and len(votes[ref]) >= 2
        kind = "named_roll_call" if named else ("tally_only_no_names" if re.search(r"\(\d+-Y \d+-N", desc) else ("voice_vote" if "voice vote" in desc else "no_vote_recorded"))
        w.writerow([bill, date, desc, ref, desc[0], level(ref, desc), a, kind])
# committee + subcommittee roll calls (names per member) — whole file minus floor votes
w = csv.writer(open(os.path.join(out_votes, "committee_and_subcommittee_roll_calls.csv"), "w", newline=""))
w.writerows([k] + v for k, v in votes.items() if re.match(r"^[HS]\d{1,5}V", k))
