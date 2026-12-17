"""Join fetched-article metadata with hand-written usability judgments.

Usage: python3 -I build_articles_csv.py MENTIONS.tsv JUDGMENTS.tsv OUT_ARTICLES.csv
MENTIONS.tsv comes from article_mentions.py; JUDGMENTS.tsv rows are
n <TAB> substantive|thin <TAB> one-sentence note. Prints per-PAC counts.
"""
import csv
import re
import sys
from collections import Counter
from urllib.parse import urlsplit

OUTLETS = {"virginiamercury.com": "Virginia Mercury", "cardinalnews.org": "Cardinal News",
           "vpm.org": "VPM News", "virginiabusiness.com": "Virginia Business"}


def outlet(url):
    host = urlsplit(url).netloc.lower()
    return OUTLETS[host[4:] if host.startswith("www.") else host]


def clean_title(title):
    return re.sub(r"\s+(•|-)\s+Virginia (Mercury|Business)$", "", title).strip()


def main(mentions_tsv, judgments_tsv, out_csv):
    judged = {r[0]: r[1:] for r in csv.reader(open(judgments_tsv, encoding="utf-8"), delimiter="\t") if r}
    fetched = list(csv.DictReader(open(mentions_tsv, encoding="utf-8"), delimiter="\t"))
    assert set(judged) <= {r["n"] for r in fetched}, "judgment for an article that was not fetched"
    checked, usable, years = Counter(), Counter(), Counter()
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["pac_key", "outlet", "title_as_served", "url", "date_published", "strength", "note"])
        for r in fetched:
            checked[r["pac_key"]] += 1
            if r["n"] not in judged:
                continue
            strength, note = judged[r["n"]]
            assert strength in ("substantive", "thin") and r["published"], r["n"]
            usable[(r["pac_key"], strength)] += 1
            years[r["published"][:4]] += 1
            w.writerow([r["pac_key"], outlet(r["url"]), clean_title(r["title"]), r["url"],
                        r["published"], strength, note])
    for key in checked:
        print(key, "checked", checked[key], "substantive", usable[(key, "substantive")], "thin", usable[(key, "thin")])
    print("by year", sorted(years.items()))


if __name__ == "__main__":
    assert clean_title("A - B • Virginia Mercury") == "A - B"
    main(*sys.argv[1:4])
