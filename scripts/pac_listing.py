"""Parse saved cfreports PAC listing pages into one CSV (name, committee URL).

Usage: python3 -I pac_listing.py RAW_DIR OUT_CSV
Reads pac_list_p*.html in RAW_DIR. Data only: nothing in RAW_DIR is executed.
"""
import csv
import glob
import html
import os
import re
import sys

ROW = re.compile(r"<tr>(.*?)</tr>", re.S)
NAME = re.compile(r'class="committeeName">\s*<div>(.*?)</div>', re.S)
LINK = re.compile(r'href="(/Committee/Index/[0-9a-f-]+)"')


def rows(page):
    for block in ROW.findall(page):
        name, link = NAME.search(block), LINK.search(block)
        if name and link:
            clean = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", name.group(1)))).strip()
            yield clean, "https://cfreports.elections.virginia.gov" + link.group(1)


def main(raw_dir, out_csv):
    found = sorted({r for p in glob.glob(os.path.join(raw_dir, "pac_list_p*.html"))
                    for r in rows(open(p, encoding="utf-8", errors="replace").read())})
    assert found, "no rows parsed: page markup changed?"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["committee_name", "committee_url"])
        w.writerows(found)
    print(len(found), "committees")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
