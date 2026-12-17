"""Parse saved IIS directory-listing pages from apps.elections.virginia.gov/SBE_CSV/CF/ into rows.

Usage: python3 -I sbe_listing.py <listing.html> [...]   -> prints folder<TAB>date<TAB>bytes_or_dir<TAB>name
"""
import html
import re
import sys

ROW = re.compile(r"(\d+/\d+/\d{4})\s+\d+:\d+ [AP]M\s+(&lt;dir&gt;|\d+)\s*<A HREF=\"([^\"]+)\">([^<]*)</A>", re.I)


def rows(text):
    return [(d, "dir" if s.startswith("&") else int(s), html.unescape(h), html.unescape(n)) for d, s, h, n in ROW.findall(text)]


assert rows(' 6/27/2017 12:47 PM        &lt;dir&gt; <A HREF="/a/2012_03/">2012_03</A><br> 1/1/2020  5:15 PM   123 <A HREF="/a/b.csv">b.csv</A>') == [
    ("6/27/2017", "dir", "/a/2012_03/", "2012_03"), ("1/1/2020", 123, "/a/b.csv", "b.csv")]

if __name__ == "__main__":
    for p in sys.argv[1:]:
        for d, s, h, n in rows(open(p, encoding="utf-8", errors="replace").read()):
            print(h.rsplit("/", 2 if s == "dir" else 1)[0].rsplit("/", 1)[-1] if s != "dir" else "(root)", d, s, n, sep="\t")
