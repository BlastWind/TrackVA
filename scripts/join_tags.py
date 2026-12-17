"""Join hand-assigned industry tags (rank|code|confidence|reason) onto the top-donor list.

Usage: python3 -I join_tags.py <top_donors_csv> <tags_by_rank_txt> <out_csv>
"""
import collections as C
import csv
import sys

INDUSTRIES = {
    "PARTY": "Party & caucus committees", "CAND": "Candidate & leadership committees",
    "IDEO": "Ideological & single-issue groups", "ENERGY": "Energy, utilities & mining", "HEALTH": "Health care",
    "FIN": "Finance, insurance & banking", "REALCON": "Real estate & construction", "LAW": "Lawyers & law firms",
    "LABOR": "Labor unions", "BEV": "Alcohol & beverages", "TOB": "Tobacco", "GAMING": "Gambling & casinos",
    "TECH": "Technology & telecom", "TRANSPORT": "Transportation & auto", "AGRI": "Agriculture, food & fishing",
    "RETAIL": "Retail, hospitality & consumer services", "MFG": "Manufacturing & defense",
    "PUBSEC": "Public sector & government employees", "BIZ": "General business & consulting",
    "NONE": "No industry (retired / not employed individual)", "OTHER": "Other (clear business, no category)",
    "UNK": "Unknown / cannot tell",
}


def main(top, tags, out):
    t = {}
    for line in open(tags, encoding="utf-8"):
        rank, code, conf, reason = line.rstrip("\n").split("|", 3)
        assert code in INDUSTRIES and conf in ("high", "medium", "low"), line
        t[rank] = (code, conf, reason)
    rows = list(csv.DictReader(open(top, encoding="utf-8")))
    assert set(t) == {r["rank"] for r in rows}, "every donor needs exactly one tag"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rank", "donor_name", "employer", "occupation_or_business", "is_individual", "city_state", "total_amount",
                    "n_recipient_committees", "sample_years", "industry", "confidence", "reason", "hand_check"])
        for r in rows:
            code, conf, reason = t[r["rank"]]
            w.writerow([r["rank"], r["donor_name"], r["employer"], r["occupation_or_business"], r["is_individual"], r["city_state"],
                        r["total_amount"], r["n_recipient_committees"], r["sample_years"], INDUSTRIES[code], conf, reason, ""])
    amt = lambda rs: sum(float(r["total_amount"]) for r in rs)
    for label, key in (("confidence", lambda r: t[r["rank"]][1]), ("industry", lambda r: INDUSTRIES[t[r["rank"]][0]]),
                       ("individual", lambda r: r["is_individual"] + "/" + t[r["rank"]][1])):
        c = C.defaultdict(list)
        for r in rows:
            c[key(r)].append(r)
        print(label)
        for k, v in sorted(c.items(), key=lambda kv: -len(kv[1])):
            print(f"  {k}: {len(v)} donors, ${amt(v):,.0f}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
