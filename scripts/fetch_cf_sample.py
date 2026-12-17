"""Fetch a polite sample of campaign finance report XMLs from cfreports.elections.virginia.gov.

Usage: python3 -I fetch_cf_sample.py <cache_dir>
One request at a time, >=1.1 s apart, cached on disk so reruns do not re-fetch.
Only host contacted: cfreports.elections.virginia.gov.
"""
import html
import os
import re
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://cfreports.elections.virginia.gov"
UA = "Mozilla/5.0 (research data-feasibility check)"
SEARCHES = [("for Delegate", 14), ("for Senate", 6)]  # (committee-name search, max result pages)
MAX_COMMITTEES = 200
YEARS = {"2025": 260, "2015": 200}  # report year -> max report XMLs
last = [0.0]


def get(path, cache_path):
    if os.path.exists(cache_path):
        return open(cache_path, encoding="utf-8-sig", errors="replace").read()
    assert path.startswith("/"), path  # never leave the one allowed host
    time.sleep(max(0, 1.1 - (time.time() - last[0])))
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA})
    try:
        data = urllib.request.urlopen(req, timeout=60).read()
    except Exception as e:  # skip a failed page, do not retry-hammer
        last[0] = time.time()
        print("FAIL", path, e, flush=True)
        return ""
    last[0] = time.time()
    open(cache_path, "wb").write(data)
    return data.decode("utf-8-sig", errors="replace")


def main(cache):
    for d in ("search", "committee", "xml"):
        os.makedirs(os.path.join(cache, d), exist_ok=True)
    committees = {}
    for term, pages in SEARCHES:
        for p in range(1, pages + 1):
            q = urllib.parse.urlencode({"CommitteeName": term, "CommitteeType": "Candidate Campaign Committee", "page": p})
            t = get("/?" + q, os.path.join(cache, "search", f"{term.replace(' ', '_')}_{p}.html"))
            found = re.findall(r'(?s)<td class="committeeName">\s*<div>\s*(.*?)\s*</div>.*?/Committee/Index/([0-9a-f-]{36})', t)
            if not found:
                break
            for name, gid in found:
                committees[gid] = html.unescape(name)
    print(len(committees), "committees found", flush=True)

    todo = {y: [] for y in YEARS}
    for gid in list(committees)[:MAX_COMMITTEES]:
        t = get("/Committee/Index/" + gid, os.path.join(cache, "committee", gid + ".html"))
        rows = re.findall(r'(?s)<tr class="report">(.*?)</tr>', t)
        seen = set()
        for r in rows:  # newest first; the first row per period is the latest amendment
            m = re.search(r'(\d\d/\d\d/(\d{4}))\s*to\s*(\d\d/\d\d/\d{4})', r)
            link = re.search(r'/Report/Index/(\d+)', r)
            money = re.findall(r'\$([\d,]+\.\d\d)', r)
            if not (m and link and money):
                continue
            key = (m.group(1), m.group(3))
            if key in seen or m.group(2) not in todo:
                continue
            seen.add(key)
            if float(money[0].replace(",", "")) > 0:  # contributions received this period
                todo[m.group(2)].append(link.group(1))
    for y, ids in todo.items():
        print(y, len(ids), "reports with contributions; fetching up to", YEARS[y], flush=True)
        for rid in ids[:YEARS[y]]:
            get("/Report/ReportXML/" + rid, os.path.join(cache, "xml", f"{y}_{rid}.xml"))
    print("done", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
