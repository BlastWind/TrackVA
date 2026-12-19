"""The topic registry (plan.md, "Reorganisation, 2026-12-19"): one list of topics for every jurisdiction and
session, each with a permanent id, only ever added to. data/registry/topics.json.

A topic folded into another stays in the registry with status "merged" and merged_into, so its id keeps meaning
something. Subjects are tags. The registry holds the subjects a topic was drafted under; the build adds the
subjects of topics folded into it (from the ledger).

  build    first fill (2026-12-19): the 2026 drafts in data/axes/session2026/final/topics.json, read through the
           ledger's merges. Refuses to overwrite an existing registry.
  nearest  the check before a new topic gets an id: for each proposed topic in a JSON file ({"topics": [{id,
           question, end_a, end_b}]}), list the registry topics nearest to it by shared words into a CSV, for a
           rater run (scripts/raters.py) that decides same / narrower / broader / new. A proposal gets an id only
           as "new"; otherwise its bills go to the existing topic, or it joins the tree.

Usage: python3 -I scripts/topic_registry.py build <repo root>
       python3 -I scripts/topic_registry.py nearest <repo root> <proposals.json> <out.csv> [k]
"""
import csv, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger as LG  # noqa: E402
from topic_overlaps import jaccard, words  # noqa: E402

REGISTRY = "data/registry/topics.json"


def path(root):
    return Path(root) / REGISTRY


def load(root):
    return json.loads(path(root).read_text())


def build(root):
    p = path(root)
    assert not p.exists(), "the registry exists already; it is only added to, never rebuilt"
    final = json.loads((root / "data/axes/session2026/final/topics.json").read_text())
    folds = LG.topic_folds(LG.load(LG.path(root)))
    topics = []
    for t in final["topics"]:
        into = folds.get(t["id"], (None, False))[0]
        topics.append({"id": t["id"], "question": t["question"], "end_a": t["end_a"], "end_b": t["end_b"],
                       "subjects": [t["subject"]], "status": "merged" if into else t["status"],
                       **({"merged_into": into} if into else {}),
                       "seen_in": [{"jurisdiction": "va", "session": "2026"}],
                       "source": "data/axes/session2026/final/topics.json"})
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"subjects": final["subjects"], "topics": topics}, indent=1))
    print(f"registry: {len(topics)} topics ({sum(t['status'] == 'merged' for t in topics)} merged) -> {REGISTRY}")


def nearest(registry, proposals, k=5):
    """[(proposal id, registry id, score)] for the k nearest live registry topics to each proposal, by shared words
    in the question and both ends."""
    text = lambda t: words(" ".join((t["question"], t["end_a"], t["end_b"])))
    live = [(t["id"], text(t)) for t in registry["topics"] if t["status"] != "merged"]
    out = []
    for p in proposals:
        w = text(p)
        best = sorted(((round(jaccard(w, v), 3), i) for i, v in live), reverse=True)[:k]
        out += [(p["id"], i, s) for s, i in best if s > 0]
    return out


def _self_check():
    reg = {"topics": [
        {"id": "t1", "question": "Limits on rent increases", "end_a": "Caps rent increases", "end_b": "Removes caps", "status": "draft"},
        {"id": "t2", "question": "Menhaden fishing in the Bay", "end_a": "Limits fishing", "end_b": "Allows fishing", "status": "draft"},
        {"id": "t3", "question": "Limits on rent increases", "end_a": "x", "end_b": "y", "status": "merged"}]}
    got = nearest(reg, [{"id": "p", "question": "How much a landlord may raise rent", "end_a": "Caps rent increases",
                         "end_b": "Removes caps on rent increases"}], k=2)
    assert got[0][:2] == ("p", "t1") and all(i != "t3" for _, i, _ in got), got  # merged topics never offered


_self_check()

if __name__ == "__main__":
    root = Path(sys.argv[2]).resolve()
    if sys.argv[1] == "build":
        build(root)
    else:
        reg, props = load(root), json.loads(Path(sys.argv[3]).read_text())["topics"]
        rows = nearest(reg, props, int(sys.argv[5]) if len(sys.argv) > 5 else 5)
        by = {t["id"]: t for t in reg["topics"]}
        pr = {t["id"]: t for t in props}
        with open(sys.argv[4], "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["pair", "proposal", "question_1", "end_a_1", "end_b_1", "existing", "question_2", "end_a_2",
                        "end_b_2", "word_overlap"])
            for a, b, s in rows:
                w.writerow([f"{a}|{b}", a, pr[a]["question"], pr[a]["end_a"], pr[a]["end_b"], b, by[b]["question"],
                            by[b]["end_a"], by[b]["end_b"], s])
        print(f"{len(rows)} proposal-to-registry pairs -> {sys.argv[4]}")
