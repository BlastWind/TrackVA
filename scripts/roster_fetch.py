"""Districts and parties of current members, from the two chambers' official member lists.

Usage: python3 -I scripts/roster_fetch.py fetch   download the two pages (git-ignored: they carry phone numbers and emails)
       python3 -I scripts/roster_fetch.py parse   write data/samples/08_rosters/official_districts.csv (id, district, party)
       python3 -I scripts/roster_fetch.py check   self-check of the parsers on small made-up pages

Why: LIS's Members.csv has no district, and campaign filings are a poor stand-in (a committee can keep its pre-2024
district number, or leave the field blank). The official lists only hold members serving now, so a member who left
during the session is not on them; build_db.py falls back to the filings for those, with a guard.
One request a second, redirects refused, generic client name. The pages are untrusted data: parsed, never run.
"""
import csv, html, re, sys, time, urllib.request
from datetime import date
from pathlib import Path

W = Path(__file__).resolve().parent.parent
RAW = W / "data/samples/08_rosters/raw"
OUT = W / "data/samples/08_rosters/official_districts.csv"
PAGES = {
    "House": ("https://house.vga.virginia.gov/members", RAW / "house_members.html"),
    "Senate": ("https://apps.senate.virginia.gov/Senator/index.php", RAW / "senate_members.html"),
}
PARTY = {"d": "D", "r": "R", "i": "I", "democrat": "D", "democratic": "D", "republican": "R", "independent": "I"}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def fetch():
    RAW.mkdir(parents=True, exist_ok=True)
    opener = urllib.request.build_opener(NoRedirect)
    for i, (url, out) in enumerate(PAGES.values()):
        if i:
            time.sleep(1)
        with opener.open(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=60) as r:
            out.write_bytes(r.read())
        (out.parent / (out.name + ".retrieved")).write_text(f"{url}\n{date.today().isoformat()}\n")
        print(f"{url} -> {out.relative_to(W)}")


def _text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def parse_house(page):
    """[(lis_id, name, district, party)]. Each member card links /members/H0nnn; its text holds "District: n".
    Party comes from the table row (the cell after the room number); blank if not found."""
    out = []
    for m in re.finditer(r'href="/members/(H\d{4})"[^>]*>([^<]+)</a>', page):
        if any(m.group(1) == o[0] for o in out):
            continue
        tail = _text(page[m.end():m.end() + 2000])
        d = re.search(r"District: (\d+)", tail)
        out.append((m.group(1), _text(m.group(2)), d.group(1) if d else "", ""))
    # The searchable table: "<last>, <first> <room> <party letter> (phone)..." in lower case, one per member.
    for i, (lid, name, d, _) in enumerate(out):
        p = re.search(re.escape(name.lower()) + r" \d+ ([dri]) ", html.unescape(page).lower())
        out[i] = (lid, name, d, PARTY[p.group(1)] if p else "")
    return out


def parse_senate(page):
    """[(senate site id, name, district, party)]: memberpage.php?id=S100 links with a "District n" chip
    and "Party: X" right after."""
    out = []
    for m in re.finditer(r'memberpage\.php\?id=(S\d+)\s*"\s*>([^<]+)</a>', page):
        tail = _text(page[m.end():m.end() + 1500])
        d, p = re.search(r"District (\d+)", tail), re.search(r"Party: (\w+)", tail)
        out.append((m.group(1), _text(m.group(2)), d.group(1) if d else "", PARTY.get(p.group(1).lower(), "") if p else ""))
    return out


def last_name(name):
    """Last name from "Last, First" or "First M. Last"; suffixes dropped."""
    name = name.split(",")[0] if "," in name else name
    toks = [t for t in re.findall(r"[a-z][a-z'\-]*", name.lower()) if t not in {"jr", "sr", "ii", "iii"}]
    return toks[-1] if toks else ""


def senate_lis_id(site_id, name, lis):
    """The Senate site's S100 is LIS's S0100. Accepted only if the LIS member of that id has the same last name."""
    lid = "S" + site_id[1:].zfill(4)
    return lid if lid in lis and last_name(lis[lid]) == last_name(name) else ""


def parse():
    with open(W / "data/samples/08_rosters/2026_csv/Members.csv", encoding="utf-8-sig", newline="") as f:
        lis = {r["MBR_MBRNO"].strip(): r["MBR_NAME"].strip() for r in csv.DictReader(f)}
    rows, problems, notes = [], [], []
    for body, (url, path) in PAGES.items():
        page = path.read_text(encoding="utf-8", errors="replace")
        retrieved = (path.parent / (path.name + ".retrieved")).read_text().split()[1]
        for sid, name, d, p in (parse_house if body == "House" else parse_senate)(page):
            lid = sid if body == "House" else senate_lis_id(sid, name, lis)
            if body == "House" and lid not in lis:  # seated after the session's files were made: noted, not used
                notes.append(f"{body} {sid} {name} (district {d}): on today's roster, not in the session's LIS members")
                continue
            if not lid or last_name(lis[lid]) != last_name(name):
                problems.append(f"{body} {sid} {name}: no LIS member with that id and last name")
                continue
            rows.append(dict(lis_id=lid, body=body, name_on_roster=name, district=d, party=p,
                             source_url=url, retrieved=retrieved))
    for body, n in (("House", 100), ("Senate", 40)):
        got = [r for r in rows if r["body"] == body]
        if len(got) != len({r["district"] for r in got}) or not all(r["district"] and r["party"] for r in got):
            problems.append(f"{body}: a district shared or a district or party missing")
        if len(got) + sum(n.startswith(body) for n in notes) != n:
            problems.append(f"{body}: {len(got)} members on the roster (expected {n})")
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: r["lis_id"]))
    print(f"{len(rows)} members -> {OUT.relative_to(W)}")
    for p in notes:
        print("note:", p)
    for p in problems:
        print("PROBLEM:", p)
    return not problems


def check():
    h = ('<a class="x" href="/members/H0207">McQuinn, Delores L.</a> Capitol Office: 914 District: 81 Description: '
         '<a href="/members/H0207">McQuinn, Delores L.</a> <td>mcquinn, delores l. 914 d (804) 698</td>')
    assert parse_house(h.replace("McQuinn", "O&#39;Quinn").replace("mcquinn", "o&#39;quinn"))[0][3] == "D"
    assert parse_house(h) == [("H0207", "McQuinn, Delores L.", "81", "D")], parse_house(h)
    s = ('<a class="t" href="//apps.senate.virginia.gov/Senator/memberpage.php?id=S100 "> Scott A. Surovell </a></h5>'
         '<span class="senator-chip"> District 34 </span> <strong>Party:</strong> Democrat </span>')
    assert parse_senate(s) == [("S100", "Scott A. Surovell", "34", "D")], parse_senate(s)
    assert senate_lis_id("S100", "Scott A. Surovell", {"S0100": "Scott A. Surovell"}) == "S0100"
    assert senate_lis_id("S100", "Scott A. Surovell", {"S0100": "Someone Else"}) == ""  # id alone is not enough
    assert last_name("Tata, Anne Ferrell H.") == "tata" and last_name("Barry D. Knight Jr.") == "knight"
    print("roster parser self-check passes")


if __name__ == "__main__":
    {"fetch": fetch, "parse": lambda: sys.exit(0 if parse() else 1), "check": check}[sys.argv[1]]()
