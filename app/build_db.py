"""Build app/trackva.db, the token block of app/static/style.css and the page data in app/static/data/.

Run: python3 -I app/build_db.py
Reads the LIS 2026 bulk CSVs, the topic files in data/axes/energy/final/ and two months of campaign
finance report headers, as data only. Everything it writes stays inside app/.
"""
import csv, json, re, sqlite3, sys
from pathlib import Path

W = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(W / "scripts"))
from build_axes_energy import floor_votes  # noqa: E402  (floor and final passage logic lives there)
from build_partB import clean, norm, read_csv  # noqa: E402

LIS = W / "data/samples/06_bill_text/2026_csv"
ROSTERS = W / "data/samples/08_rosters/2026_csv"
ROSTER = ROSTERS / "Members.csv"
AXES = W / "data/axes/session2026/final"  # every subject, energy included
MONEY_PARTY = W / "data/money/member_party.csv"  # optional: party and district found from more months of filings
REPORTS = [W / "data/samples/01_contributions/raw" / m / "Report.csv" for m in ("2025_07", "2025_10")]
TOKENS = W / "design-system/project/tokens.json"
CSS = W / "app/static/style.css"
DB = W / "app/trackva.db"

JUR = "va"
SESSION_CODE, SESSION_NAME = "20261", "2026 regular session"
SESSION_START = "2026-01-14"  # first day of the session: the earliest date these files attest a name
RETRIEVED = "2026-12-17"
LIS_FILES = "https://lis.blob.core.windows.net/lisfiles/20261/"
BODY = {"H": "House", "S": "Senate"}
TALLY = re.compile(r"\((\d+)-Y (\d+)-N")
# Committee vote ids (data/findings/legislation.md): H14V2610034 is House committee 14, H14003V2610048 its
# subcommittee 003, S2V1869 Senate committee 2 (not zero-padded). Senate subcommittee votes are not recorded.
COMMITTEE_VOTE = re.compile(r"([HS])(\d{1,2})(\d{3})?V\d+")

SCHEMA = """
CREATE TABLE names (id TEXT, kind TEXT, name TEXT, valid_from TEXT, valid_to TEXT, jurisdiction TEXT, source TEXT);
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE member (id TEXT PRIMARY KEY, jurisdiction TEXT, body TEXT, lis_id TEXT UNIQUE, name_raw TEXT,
                     party TEXT, district TEXT, party_source_raw TEXT);
CREATE TABLE bill (id TEXT PRIMARY KEY, jurisdiction TEXT, body TEXT, session TEXT, number TEXT, title_raw TEXT,
                   lis_url TEXT);
-- shortcut: subjects are the top level of the topic tree, kept as a flat table, fold into one tree when a
-- second level is needed.
CREATE TABLE subject (id TEXT PRIMARY KEY, name TEXT);
CREATE TABLE topic (id TEXT PRIMARY KEY, jurisdiction TEXT, body TEXT, question TEXT, end_a TEXT, end_b TEXT,
                    status TEXT, subject_id TEXT);
-- centrality: 'main' if the topic is what the bill is mainly about, 'secondary' for a side provision (shown,
-- never counted in a member's score).
CREATE TABLE assignment (bill_id TEXT, topic_id TEXT, jurisdiction TEXT, body TEXT, end TEXT, reason TEXT,
                         basis TEXT, centrality TEXT);
CREATE TABLE roll_call (id TEXT, bill_id TEXT, jurisdiction TEXT, body TEXT, stage TEXT, history_raw TEXT,
                        date_raw TEXT, yeas INTEGER, nays INTEGER, printed_yeas INTEGER, printed_nays INTEGER,
                        lis_url TEXT, committee TEXT, motion TEXT, motion_raw TEXT, PRIMARY KEY (id, bill_id));
-- stage: 'final passage', 'committee' or 'subcommittee'. committee, motion (report, kill, other) and motion_raw
-- are filled for the last two only.
CREATE TABLE member_vote (roll_call_id TEXT, member_id TEXT, jurisdiction TEXT, body TEXT, vote TEXT,
                          PRIMARY KEY (roll_call_id, member_id));
"""


def person_key(name):
    """(last name, set of given names) for matching one person across two spellings. Initials, titles and
    suffixes are dropped; a quoted nickname counts as a given name."""
    toks = re.findall(r"[a-z][a-z'\-]*", name.lower().replace(".", ""))
    toks = [t for t in toks if t not in {"jr", "sr", "ii", "iii", "iv", "mr", "mrs", "ms", "dr", "hon", "miss"}]
    return (toks[-1], {t for t in toks[:-1] if len(t) > 1}) if toks else ("", set())


def match_parties(members, reports):
    """members: [(lis_id, name)]. Returns {lis_id: (party letter, district, raw text of the matched rows)}.
    A match needs the same last name and one shared given name on a House or Senate candidate committee,
    and every matched row must name the same party. District is taken only from rows for the member's
    own chamber, and only if they all agree. No match, or any disagreement, leaves the field blank."""
    cands = []
    for r in reports:
        office = r["OfficeSought"].lower()
        ch = "H" if "house" in office else "S" if "senate" in office else ""  # these files hold no federal offices
        if ch and r["CandidateName"].strip():
            cands.append((person_key(r["CandidateName"]), ch, r))
    out = {}
    for lis_id, name in members:
        last, given = person_key(name)
        rows = [(ch, r) for (cl, cg), ch, r in cands if cl == last and cg & given]
        parties = {r["Party"].strip() for _, r in rows}
        if len(parties) != 1:
            continue
        letter = {"Democratic": "D", "Republican": "R", "Independent": "I"}.get(parties.pop(), "")
        dists = {str(int(m.group(1))) for ch, r in rows if ch == lis_id[0] for m in [re.search(r"(\d+)", r["District"])] if m}
        raw = sorted({f"{r['CandidateName'].strip()} | {r['Party']} | {r['OfficeSought']} | {r['District']}" for _, r in rows})
        if letter:
            out[lis_id] = (letter, dists.pop() if len(dists) == 1 else "", "; ".join(raw))
    return out


def motion_kind(desc):
    """The motion a committee voted on, from its history line: report (advance the bill), kill (pass by
    indefinitely, table, continue to a later year) or other. It names the motion, not the outcome:
    on "Failed to report (6-Y 8-N)" the motion was to report, and the 6 voted for the bill."""
    d = desc.lower()
    # shortcut: a kill motion that failed is "other" (3 lines in 2026, and one of them, HB539, prints 7-Y 3-N,
    # so which way a Yes went is unclear), orient them when LIS's vote page for one has been read.
    if re.search(r"failed to recommend (laying|passing|striking|continuing)", d):
        return "other"
    if re.search(r"\b(reported from|recommends reporting|failed to (report|recommend reporting))", d):
        return "report"
    # Striking a bill is usually done at its own sponsor's request: a courtesy, not a position on the bill.
    if re.search(r"stricken|striking", d):
        return "other"
    if re.search(r"pass(ed|ing) by indefinitely|tabled in|laying on the table|continu", d):
        return "kill"
    return "other"


def committee_names():
    """{(chamber letter, committee number): name} and {(chamber, committee, subcommittee number): name}."""
    coms = {(r["COM_COMNO"][0], int(r["COM_COMNO"][1:])): clean(r["COM_NAME"]) for r in read_csv(ROSTERS / "Committees.csv")}
    subs = {(r["CHAMBER"].strip(), int(r["COMMITTEE_NUMBER"].strip()[1:]), r["SUBCOMMITTEE_NUMBER"].strip()): clean(r["SUBCOMMITTEE_NAME"])
            for r in read_csv(ROSTERS / "SubCommittees.csv")}
    return coms, subs


def committee_calls(numbers):
    """Committee and subcommittee roll calls with named votes for the bills in numbers, in History.csv order:
    (bill, vote id, chamber letter, stage, committee name, date, history line, [(member id, vote)])."""
    named = {}
    with open(LIS / "Vote.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.reader(f):
            if len(r) > 1:  # rows holding only a vote id have no member votes
                named[r[0].strip()] = [(m.strip(), v.strip()) for m, v in zip(r[1::2], r[2::2])]
    coms, subs = committee_names()
    out = []
    for r in read_csv(LIS / "History.csv"):
        b, ref = norm(r["Bill_id"]), r["History_refid"].strip()
        m = COMMITTEE_VOTE.fullmatch(ref)
        if b in numbers and m and ref in named:
            ch, com, sub = m.group(1), int(m.group(2)), m.group(3)
            name = coms.get((ch, com), "")
            if sub:  # an unknown subcommittee leaves the name blank, which the checks in test_app.py catch
                name = f"{name}, subcommittee {subs[ch, com, sub]}" if name and (ch, com, sub) in subs else ""
            out.append((b, ref, ch, "subcommittee" if sub else "committee", name, r["History_date"],
                        clean(r["History_description"]), named[ref]))
    return out


def tokens_css(path=TOKENS):
    """The design tokens as CSS variables, light theme first, dark under prefers-color-scheme."""
    t = json.loads(path.read_text())
    colors = t["color"]["tokens"]
    fam = t["type"]["families"]
    rest = [f"--font-{k}: {v};" for k, v in fam.items()]
    for g in t["type"]["groups"]:
        for s in g["styles"]:
            rest.append(f"--type-{s['name']}: {s['fontWeight']} {s['fontSize']}/{s['lineHeight']} {fam[g['family']]};")
            if "letterSpacing" in s:
                rest.append(f"--type-{s['name']}-spacing: {s['letterSpacing']};")
    rest += [f"--{x['name']}: {x['value']};" for x in t["spacing"]["tokens"] + t["radius"]["tokens"]]
    light = [f"--{c['name']}: {c['value']['light']};" for c in colors]
    dark = [f"--{c['name']}: {c['value']['dark']};" for c in colors]
    return (":root {\n  color-scheme: light dark;\n  " + "\n  ".join(light + rest) + "\n}\n"
            "@media (prefers-color-scheme: dark) {\n  :root {\n    " + "\n    ".join(dark) + "\n  }\n}\n")


CSS_BLOCK = re.compile(r"(/\* tokens:start[^\n]*\*/\n).*?(/\* tokens:end \*/)", re.S)


def write_tokens_css():
    css, n = CSS_BLOCK.subn(lambda m: m.group(1) + tokens_css() + m.group(2), CSS.read_text())
    assert n == 1, "style.css must hold one tokens:start ... tokens:end block"
    CSS.write_text(css)


def build():
    final = json.loads((AXES / "topics.json").read_text())
    topics, subjects = final["topics"], final["subjects"]
    with open(AXES / "assignments.csv", encoding="utf-8", newline="") as f:
        assigns = list(csv.DictReader(f))
    titles = {norm(r["Bill_id"]): r["Bill_description"] for r in read_csv(LIS / "Bills.csv")}
    with open(ROSTER, encoding="utf-8-sig", newline="") as f:
        roster = [(r["MBR_MBRNO"].strip(), r["MBR_NAME"]) for r in csv.DictReader(f)]
    reports = []
    for p in REPORTS:
        with open(p, encoding="cp1252", newline="") as f:
            reports += list(csv.DictReader(f))

    numbers = sorted({norm(a["bill_number"]) for a in assigns})
    missing = [b for b in numbers if b not in titles]
    assert not missing, f"assigned bills not in Bills.csv: {missing}"
    bad = sorted({a["end"] for a in assigns} - {"A", "B", "mixed"})
    assert not bad, f"assignments.csv has ends other than A, B, mixed: {bad}"
    bad = sorted({a["centrality"] for a in assigns} - {"main", "secondary"})
    assert not bad, f"assignments.csv has centrality other than main, secondary: {bad}"
    assert {t["subject"] for t in topics} <= {s["slug"] for s in subjects}, "topic with an unknown subject"
    unknown = sorted({a["topic_id"] for a in assigns} - {t["id"] for t in topics})
    assert not unknown, f"assignments name topics not in topics.json: {unknown}"

    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB)
    con.executescript(SCHEMA)
    name = lambda id_, kind, text, source: con.execute(
        "INSERT INTO names VALUES (?,?,?,?,NULL,?,?)", (id_, kind, text, SESSION_START, JUR, source))

    # shortcut: a member who changes chamber gets a new LIS id and so two ids here (H0334 and S0135 are one
    # person), upgrade when the user rules on merging people and the names table can carry both under one id.
    parties = match_parties([(i, clean(n)) for i, n in roster], reports)
    if MONEY_PARTY.exists():  # fills blanks only; never overrides a match made here
        with open(MONEY_PARTY, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if r["party"]:
                    parties.setdefault(r["member_id"].split("-")[-1], (r["party"], r["district"], "data/money/member_party.csv"))
    for lis_id, raw in roster:
        party, district, source_raw = parties.get(lis_id, ("", "", ""))
        mid = f"{JUR}-member-{lis_id}"
        con.execute("INSERT INTO member VALUES (?,?,?,?,?,?,?,?)",
                    (mid, JUR, BODY[lis_id[0]], lis_id, raw, party, district, source_raw))
        name(mid, "legislator", clean(raw), LIS_FILES + "Members.csv")

    # Topics are shared across jurisdictions (plan.md), so their id carries no jurisdiction; the row records
    # the jurisdiction whose bills these drafts were made from, and no body.
    con.executemany("INSERT INTO subject VALUES (?,?)", [(s["slug"], s["name"]) for s in subjects])
    for t in topics:
        con.execute("INSERT INTO topic VALUES (?,?,?,?,?,?,?,?)",
                    (t["id"], JUR, "", t["question"], t["end_a"], t["end_b"], t["status"], t["subject"]))
        name(t["id"], "topic", t["question"], "data/axes/session2026/final/topics.json")

    bill_id = {b: f"{JUR}-{SESSION_CODE}-{b}" for b in numbers}
    for b in numbers:
        prefix, digits = re.match(r"([A-Z]+)(\d+)", b).groups()
        con.execute("INSERT INTO bill VALUES (?,?,?,?,?,?,?)",
                    (bill_id[b], JUR, BODY[b[0]], SESSION_NAME, b, titles[b],
                     f"https://lis.virginia.gov/bill-details/{SESSION_CODE}/{b}"))
        name(bill_id[b], "bill", f"{prefix} {digits}", LIS_FILES + "BILLS.CSV")
    for a in assigns:
        b = bill_id[norm(a["bill_number"])]
        con.execute("INSERT INTO assignment VALUES (?,?,?,?,?,?,?,?)",
                    (b, a["topic_id"], JUR, BODY[b.split("-")[-1][0]], a["end"].strip(), a["reason"], a["basis"], a["centrality"]))

    # shortcut: of the floor votes, final passage only (the last "passed" or "defeated by" line in each chamber,
    # as scripts/build_axes_energy.py finds it), add second reading and other floor votes when a view needs them.
    votes, _ = floor_votes({b: i for i, b in enumerate(numbers)}, LIS)
    calls, seen = {}, set()
    for v in votes:
        if v["final_passage"] != "yes":
            continue
        rc = f"{JUR}-{SESSION_CODE}-vote-{v['vote_id']}"
        calls.setdefault((rc, v["bill_number"]), (v, []))[1].append(v["vote"])
        if (rc, v["member_id"]) not in seen:  # a block vote is one roll call attached to several bills
            seen.add((rc, v["member_id"]))
            con.execute("INSERT INTO member_vote VALUES (?,?,?,?,?)",
                        (rc, f"{JUR}-member-{v['member_id']}", JUR, BODY[v["chamber"]], v["vote"]))
    for (rc, b), (v, cast) in calls.items():
        printed = TALLY.search(v["history_line"])
        con.execute("INSERT INTO roll_call VALUES (?,?,?,?,?,?,?,?,?,?,?,?,'','','')",
                    (rc, bill_id[b], JUR, BODY[v["chamber"]], "final passage", v["history_line"], v["history_date"],
                     cast.count("Y"), cast.count("N"), *(map(int, printed.groups()) if printed else (None, None)),
                     # shortcut: the roll call link assumes History_refid is the id LIS uses in its vote-details
                     # address (route confirmed, id not confirmed), drop to the bill page if a link fails.
                     f"https://lis.virginia.gov/vote-details/{b}/{SESSION_CODE}/{v['vote_id']}"))

    # Committee stage, after the floor votes and in History.csv order: export_json.py reads roll calls in the
    # order they were stored to find a member's last committee vote on a bill.
    # shortcut: no link to LIS for a committee roll call (the vote-details address is unconfirmed even for
    # floor votes), add one when the address has been checked against the site.
    for b, ref, ch, stage, committee, date, desc, cast in committee_calls(set(numbers)):
        rc = f"{JUR}-{SESSION_CODE}-vote-{ref}"
        if con.execute("SELECT 1 FROM roll_call WHERE id = ? AND bill_id = ?", (rc, bill_id[b])).fetchone():
            continue  # History.csv lists the same roll call twice on a few bills
        for member, vote in cast:
            if (rc, member) not in seen:
                seen.add((rc, member))
                con.execute("INSERT INTO member_vote VALUES (?,?,?,?,?)", (rc, f"{JUR}-member-{member}", JUR, BODY[ch], vote))
        votes_cast = [v for _, v in cast]
        printed = TALLY.search(desc)
        con.execute("INSERT INTO roll_call VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (rc, bill_id[b], JUR, BODY[ch], stage, desc, date, votes_cast.count("Y"), votes_cast.count("N"),
                     *(map(int, printed.groups()) if printed else (None, None)), "", committee, motion_kind(desc),
                     re.sub(r"^[HS] |\s*\(\d+-Y.*$", "", desc)))

    con.executemany("INSERT INTO meta VALUES (?,?)", [
        ("session", SESSION_NAME), ("retrieved", RETRIEVED), ("source_name", "Virginia Legislative Information System (LIS)"),
        ("source_url", "https://lis.virginia.gov/")])
    con.commit()

    for table in ("names", "member", "bill", "topic", "assignment", "roll_call", "member_vote"):
        print(f"{table}: {con.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]} rows")  # table names are constants
    for body in BODY.values():
        n, = con.execute("SELECT COUNT(DISTINCT a.topic_id) FROM assignment a JOIN roll_call r ON r.bill_id = a.bill_id "
                         "WHERE r.body = ? AND r.stage = 'final passage'", (body,)).fetchone()
        print(f"topics with a final passage vote in the {body}: {n} of {len(topics)}")
    for row in con.execute("SELECT body, stage, motion, COUNT(*) FROM roll_call WHERE stage != 'final passage' "
                           "GROUP BY body, stage, motion ORDER BY body, stage, motion"):
        print("%s %s roll calls, motion %s: %d" % tuple(row))
    for body in BODY.values():
        got, with_d, total = con.execute("SELECT SUM(party != ''), SUM(district != ''), COUNT(*) FROM member WHERE body = ?",
                                         (body,)).fetchone()
        print(f"party matched, {body}: {got} of {total} (district: {with_d})")
    con.close()


if __name__ == "__main__":
    write_tokens_css()
    build()
    sys.path.insert(0, str(W / "app"))  # -I leaves the script's folder off the path
    import export_json
    print("page data: %d topic and %d member files in app/static/data" % export_json.export())
    print("campaign money is a separate step, run after this one: python3 -I app/build_money.py")
