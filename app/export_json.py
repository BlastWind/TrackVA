"""Write the JSON files the page reads, from app/trackva.db into app/static/data/.

Run by app/build_db.py. The TypeScript server only serves these files; which end a vote moved toward is
decided here, as part of the data build.
"""
import json, re, shutil, sqlite3
from pathlib import Path

APP = Path(__file__).resolve().parent
DB = APP / "trackva.db"
OUT = APP / "static" / "data"
BODIES = ("House", "Senate")
SAFE_ID = re.compile(r"[A-Za-z0-9-]+")  # ids become file names


def orient(end, vote, centrality="main"):
    """Which end a vote moved toward: Yes on an end-A bill is A, No on it is B, the reverse for end-B bills.
    None for mixed bills, for bills where the topic is only a side provision, and for X and A (did not vote),
    which are never a position."""
    if end not in ("A", "B") or vote not in ("Y", "N") or centrality != "main":
        return None
    return end if vote == "Y" else "B" if end == "A" else "A"


def contested(yeas, nays):
    """Contested: the smaller of yeas and nays is at least 10% of their sum."""
    return yeas + nays > 0 and min(yeas, nays) * 10 >= yeas + nays


def cell(end, vote, centrality="main"):
    """One matrix cell: A or B (counted), y or n (a vote on a mixed or side-provision bill, not counted),
    - (did not vote)."""
    return orient(end, vote, centrality) or (vote.lower() if vote in ("Y", "N") else "-")


def db():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def plain(x):
    """sqlite rows to dicts, all the way down, so json can write them."""
    if isinstance(x, sqlite3.Row):
        return dict(x)
    if isinstance(x, dict):
        return {k: plain(v) for k, v in x.items()}
    return [plain(v) for v in x] if isinstance(x, list) else x


MEMBER_SQL = ("SELECT m.id, m.body, m.party, m.district, n.name FROM member m "
              "JOIN names n ON n.id = m.id AND n.valid_to IS NULL ")
BILL_SQL = ("SELECT b.id, n.name AS number, b.title_raw AS title, b.lis_url, a.topic_id, a.end, a.reason, a.basis, a.centrality "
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
              for t in con.execute("SELECT id, question, end_a, end_b, status, subject_id FROM topic ORDER BY id")}
    for a in con.execute("SELECT topic_id, bill_id, end FROM assignment"):
        t = topics[a["topic_id"]]
        t["bills"][a["end"]] += 1
        t["contested"][a["end"]] += a["bill_id"] in hot
    return {"subjects": [dict(s) for s in con.execute("SELECT id, name FROM subject WHERE id IN (SELECT subject_id FROM topic) ORDER BY name")],
            "topics": list(topics.values())}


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
        rows = [dict(members[mid], cells=[cell(b["end"], votes[b["id"]], b["centrality"]) if b["id"] in votes else "" for b in cols])
                for (bd, mid), votes in cast.items() if bd == body]
        chambers[body] = {"bills": [b["id"] for b in cols], "members": sorted(rows, key=last_name)}
    return {"topic": dict(topic), "bills": bills, "chambers": chambers}


def api_member(con, q):
    member = con.execute(MEMBER_SQL + "WHERE m.id = ?", (q.get("id", ""),)).fetchone()
    if not member:
        return None
    topics = {}
    for r in con.execute(
            "SELECT t.id AS topic_id, t.question, t.end_a, t.end_b, n.name AS number, b.lis_url AS bill_url, a.end, a.centrality, "
            "a.reason, r.yeas, r.nays, r.date_raw, r.history_raw, r.lis_url, v.vote "
            "FROM member_vote v JOIN roll_call r ON r.id = v.roll_call_id JOIN bill b ON b.id = r.bill_id "
            "JOIN names n ON n.id = b.id AND n.valid_to IS NULL JOIN assignment a ON a.bill_id = b.id "
            "JOIN topic t ON t.id = a.topic_id WHERE v.member_id = ? ORDER BY t.id", (member["id"],)):
        t = topics.setdefault(r["topic_id"], {"id": r["topic_id"], "question": r["question"], "end_a": r["end_a"],
                                              "end_b": r["end_b"], "bills": []})
        t["bills"].append({"number": r["number"], "lis_url": r["bill_url"], "end": r["end"], "centrality": r["centrality"], "reason": r["reason"],
                           "vote": r["vote"] if r["vote"] in ("Y", "N") else "did not vote",
                           "toward": orient(r["end"], r["vote"], r["centrality"]), "tally": tally(r)})
    for t in topics.values():
        t["bills"].sort(key=bill_sort)
    return {"member": dict(member), "topics": list(topics.values())}


def api_members(con, q):
    return sorted((dict(m) for m in con.execute(MEMBER_SQL)), key=last_name)


def export():
    con = db()
    shutil.rmtree(OUT, ignore_errors=True)
    (OUT / "topic").mkdir(parents=True)
    (OUT / "member").mkdir()
    write = lambda path, data: (OUT / path).write_text(json.dumps(plain(data)), encoding="utf-8")
    index, members = api_topics(con, {}), api_members(con, {})
    topics = index["topics"]
    write("meta.json", api_meta(con, {}))
    write("topics.json", index)
    write("members.json", members)
    # For the address lookup: LIS member id to the member's permanent id and current name.
    write("roster.json", {r["lis_id"]: {"id": r["id"], "name": r["name"]}
                          for r in con.execute(MEMBER_SQL.replace("m.id,", "m.id, m.lis_id,", 1))})
    for kind, rows, make in (("topic", topics, api_topic), ("member", members, api_member)):
        for r in rows:
            assert SAFE_ID.fullmatch(r["id"]), r["id"]
            write(f"{kind}/{r['id']}.json", make(con, {"id": r["id"]}))
    con.close()
    return len(topics), len(members)


if __name__ == "__main__":
    print("wrote %d topic and %d member files" % export())
