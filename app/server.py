"""Serve the TrackVA page, a few JSON endpoints from app/trackva.db, and the address lookup.

Run: python3 -I app/server.py [port]     (binds to 127.0.0.1 only)
"""
import json, re, sqlite3, sys, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

APP = Path(__file__).resolve().parent
DB = APP / "trackva.db"
STATIC = {"/": ("index.html", "text/html; charset=utf-8"),
          "/style.css": ("style.css", "text/css; charset=utf-8"),
          "/app.js": ("app.js", "text/javascript; charset=utf-8")}
BODIES = ("House", "Senate")
USER_AGENT = "Mozilla/5.0 (compatible; python-urllib)"
GEOCODER = "https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?benchmark=Public_AR_Current&format=json&address="
WHOSMY = "https://whosmy.vga.virginia.gov/legislators/search?"
PICK = " You can pick your members from the members list instead."


def orient(end, vote):
    """Which end a vote moved toward: Yes on an end-A bill is A, No on it is B, the reverse for end-B bills.
    None for mixed bills and for X and A (did not vote), which are never a position."""
    if end not in ("A", "B") or vote not in ("Y", "N"):
        return None
    return end if vote == "Y" else "B" if end == "A" else "A"


def contested(yeas, nays):
    """Contested: the smaller of yeas and nays is at least 10% of their sum."""
    return yeas + nays > 0 and min(yeas, nays) * 10 >= yeas + nays


def cell(end, vote):
    """One matrix cell: A or B (counted), y or n (a vote on a mixed bill, not counted), - (did not vote)."""
    return orient(end, vote) or (vote.lower() if vote in ("Y", "N") else "-")


def db():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


MEMBER_SQL = ("SELECT m.id, m.body, m.party, m.district, n.name FROM member m "
              "JOIN names n ON n.id = m.id AND n.valid_to IS NULL ")
BILL_SQL = ("SELECT b.id, n.name AS number, b.title_raw AS title, b.lis_url, a.topic_id, a.end, a.reason, a.basis "
            "FROM assignment a JOIN bill b ON b.id = a.bill_id JOIN names n ON n.id = b.id AND n.valid_to IS NULL ")


def last_name(m):
    return re.sub(r",? (Jr\.|Sr\.|II|III|IV)$", "", m["name"]).split()[-1].lower()


def bill_sort(b):
    prefix, digits = b["number"].split(" ")
    return prefix, int(digits)


def tally(r):
    return {"yeas": r["yeas"], "nays": r["nays"], "contested": contested(r["yeas"], r["nays"]), "date": r["date_raw"],
            "history_raw": r["history_raw"], "lis_url": r["lis_url"]}


def api_meta(con, q):
    out = dict(con.execute("SELECT key, value FROM meta").fetchall())
    out["basis"] = [r[0] for r in con.execute("SELECT DISTINCT basis FROM assignment ORDER BY basis")]
    return out


def api_topics(con, q):
    hot = {r["bill_id"] for r in con.execute("SELECT bill_id, yeas, nays FROM roll_call") if contested(r["yeas"], r["nays"])}
    topics = {t["id"]: dict(t, bills={"A": 0, "B": 0, "mixed": 0}, contested={"A": 0, "B": 0, "mixed": 0})
              for t in con.execute("SELECT id, question, end_a, end_b, status FROM topic ORDER BY id")}
    for a in con.execute("SELECT topic_id, bill_id, end FROM assignment"):
        t = topics[a["topic_id"]]
        t["bills"][a["end"]] += 1
        t["contested"][a["end"]] += a["bill_id"] in hot
    return list(topics.values())


def api_topic(con, q):
    topic = con.execute("SELECT id, question, end_a, end_b, status FROM topic WHERE id = ?", (q.get("id", ""),)).fetchone()
    if not topic:
        return None
    bills = sorted((dict(b, votes={}) for b in con.execute(BILL_SQL + "WHERE a.topic_id = ?", (topic["id"],))), key=bill_sort)
    by_id = {b["id"]: b for b in bills}
    cast = {}
    for r in con.execute("SELECT r.* FROM roll_call r JOIN assignment a ON a.bill_id = r.bill_id WHERE a.topic_id = ?",
                         (topic["id"],)):
        by_id[r["bill_id"]]["votes"][r["body"]] = tally(r)
        for v in con.execute("SELECT member_id, vote FROM member_vote WHERE roll_call_id = ?", (r["id"],)):
            cast.setdefault((r["body"], v["member_id"]), {})[r["bill_id"]] = v["vote"]
    members = {m["id"]: dict(m) for m in con.execute(MEMBER_SQL)}
    chambers = {}
    for body in BODIES:
        cols = [b for b in bills if body in b["votes"]]
        rows = [dict(members[mid], cells=[cell(b["end"], votes[b["id"]]) if b["id"] in votes else "" for b in cols])
                for (bd, mid), votes in cast.items() if bd == body]
        chambers[body] = {"bills": [b["id"] for b in cols], "members": sorted(rows, key=last_name)}
    return {"topic": dict(topic), "bills": bills, "chambers": chambers}


def api_member(con, q):
    member = con.execute(MEMBER_SQL + "WHERE m.id = ?", (q.get("id", ""),)).fetchone()
    if not member:
        return None
    topics = {}
    for r in con.execute(
            "SELECT t.id AS topic_id, t.question, t.end_a, t.end_b, n.name AS number, b.lis_url AS bill_url, a.end, "
            "a.reason, r.yeas, r.nays, r.date_raw, r.history_raw, r.lis_url, v.vote "
            "FROM member_vote v JOIN roll_call r ON r.id = v.roll_call_id JOIN bill b ON b.id = r.bill_id "
            "JOIN names n ON n.id = b.id AND n.valid_to IS NULL JOIN assignment a ON a.bill_id = b.id "
            "JOIN topic t ON t.id = a.topic_id WHERE v.member_id = ? ORDER BY t.id", (member["id"],)):
        t = topics.setdefault(r["topic_id"], {"id": r["topic_id"], "question": r["question"], "end_a": r["end_a"],
                                              "end_b": r["end_b"], "bills": []})
        t["bills"].append({"number": r["number"], "lis_url": r["bill_url"], "end": r["end"], "reason": r["reason"],
                           "vote": r["vote"] if r["vote"] in ("Y", "N") else "did not vote",
                           "toward": orient(r["end"], r["vote"]), "tally": tally(r)})
    for t in topics.values():
        t["bills"].sort(key=bill_sort)
    return {"member": dict(member), "topics": list(topics.values())}


def api_members(con, q):
    return sorted((dict(m) for m in con.execute(MEMBER_SQL)), key=last_name)


API = {"/api/meta": api_meta, "/api/topics": api_topics, "/api/topic": api_topic, "/api/member": api_member,
       "/api/members": api_members}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):  # a redirect becomes an error: never follow to another host
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with OPENER.open(req, timeout=10) as r:
        return json.loads(r.read(1_000_000))


def check_address(address):
    """The trimmed address, or None if it is not a plausible street address."""
    if not isinstance(address, str):
        return None
    address = " ".join(address.split())
    return address if 5 <= len(address) <= 200 and re.fullmatch(r"[\w .,#'/&-]+", address) else None


def lis_id(member_key):
    """Who's My Legislator member_key to LIS member id: chamber letter, number zero-padded to four digits
    (H0212 stays H0212, S114 becomes S0114). Checked against Members.csv for both members in the saved response."""
    m = re.fullmatch(r"([HS])(\d{1,4})", str(member_key))
    return m.group(1) + m.group(2).zfill(4) if m else ""


def lookup(address, fetch=get_json):
    """(status, body). One request to each upstream. The address is never stored or logged, here or in errors."""
    address = check_address(address)
    if not address:
        return 400, {"error": "Enter a Virginia street address with city and ZIP code, up to 200 characters, "
                              "using letters, digits and . , # ' / & - only."}
    try:
        matches = fetch(GEOCODER + urllib.parse.quote(address))["result"]["addressMatches"]
    except Exception:
        return 502, {"error": "The U.S. Census geocoder could not be reached or gave an unreadable answer." + PICK}
    if not matches:
        return 404, {"error": "The U.S. Census geocoder did not recognize that address." + PICK}
    try:
        state = matches[0]["addressComponents"]["state"]
        lat, lng = float(matches[0]["coordinates"]["y"]), float(matches[0]["coordinates"]["x"])
    except (KeyError, TypeError, ValueError):
        return 502, {"error": "The U.S. Census geocoder gave an unreadable answer." + PICK}
    if state != "VA":
        return 404, {"error": "The U.S. Census geocoder placed that address outside Virginia." + PICK}
    try:
        found = fetch(WHOSMY + urllib.parse.urlencode({"lat": f"{lat:.5f}", "lng": f"{lng:.5f}"}))
        keys = {"delegate": lis_id(found["delegate"]["member_key"]), "senator": lis_id(found["senator"]["member_key"])}
    except Exception:
        return 502, {"error": "Virginia's Who's My Legislator service could not be reached or gave an unreadable "
                              "answer." + PICK}
    con = db()
    out = {role: con.execute(MEMBER_SQL + "WHERE m.lis_id = ?", (key,)).fetchone() for role, key in keys.items()}
    con.close()
    if not all(out.values()):
        return 404, {"error": "Who's My Legislator named a member who is not in the 2026 session roster." + PICK}
    return 200, {role: {"id": m["id"], "name": m["name"]} for role, m in out.items()}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # method, path without query, status: nothing a visitor typed
        status = args[1] if len(args) > 1 and str(args[1]).isdigit() else ""
        sys.stderr.write(f"{getattr(self, 'command', '')} {getattr(self, 'path', '').split('?')[0]} {status}\n")

    def send(self, status, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Security-Policy", "default-src 'self'")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urllib.parse.urlsplit(self.path)
        if url.path in STATIC:
            name, ctype = STATIC[url.path]
            return self.send(200, (APP / "static" / name).read_bytes(), ctype)
        if url.path in API:
            con = db()
            out = API[url.path](con, dict(urllib.parse.parse_qsl(url.query)))
            con.close()
            return self.send(200, out) if out is not None else self.send(404, {"error": "not found"})
        self.send(404, {"error": "not found"})

    def do_POST(self):
        # JSON only: a page on another site cannot send this content type without a preflight we never answer.
        length = self.headers.get("Content-Length", "")
        if (self.path != "/api/lookup" or self.headers.get("Content-Type", "").split(";")[0] != "application/json"
                or not length.isdigit() or int(length) > 2000):
            return self.send(400, {"error": "bad request"})
        try:
            address = json.loads(self.rfile.read(int(length))).get("address")
        except (ValueError, AttributeError):
            return self.send(400, {"error": "bad request"})
        self.send(*lookup(address))


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"TrackVA on http://127.0.0.1:{port}/")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
