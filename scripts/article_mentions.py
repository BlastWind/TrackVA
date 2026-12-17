"""Show where a group is named in saved news pages, so a person can judge usability.

Usage: python3 -I article_mentions.py URLS.tsv HTML_DIR OUT.tsv
URLS.tsv rows: pac_key <TAB> name regex <TAB> url. HTML_DIR holds NNN.html, one
per row (1-based row number). OUT.tsv gets pac_key, url, http title, published
date, mention count, and short context windows (for review only, not for reuse).
"""
import csv
import html
import os
import re
import sys

WINDOW = 260


def text_of(page):
    body = re.sub(r"<(script|style|noscript)\b.*?</\1>", " ", page, flags=re.S | re.I)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body)))


def meta(page, *names):
    for name in names:
        m = re.search(r'<meta[^>]+(?:property|name)="%s"[^>]+content="([^"]*)"' % re.escape(name), page)
        if m:
            return html.unescape(m.group(1))
    return ""


def windows(text, pattern, limit=3):
    out, last = [], -WINDOW
    for m in re.finditer(pattern, text):
        if m.start() - last < WINDOW:
            continue
        last = m.start()
        out.append(text[max(0, m.start() - WINDOW):m.end() + WINDOW])
        if len(out) == limit:
            break
    return out


def main(urls_tsv, html_dir, out_tsv):
    rows = [l.rstrip("\n").split("\t") for l in open(urls_tsv, encoding="utf-8") if l.strip()]
    with open(out_tsv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["n", "pac_key", "url", "title", "published", "bytes", "mentions", "context"])
        for n, (key, pattern, url) in enumerate(rows, 1):
            path = os.path.join(html_dir, "%03d.html" % n)
            page = open(path, encoding="utf-8", errors="replace").read() if os.path.exists(path) else ""
            text = text_of(page)
            m = re.search(r"<title[^>]*>(.*?)</title>", page, re.S)
            title = meta(page, "og:title") or (html.unescape(m.group(1)).strip() if m else "")
            date = meta(page, "article:published_time", "datePublished", "date")
            if not date:
                d = re.search(r'"datePublished"\s*:\s*"([^"]+)"', page)
                date = d.group(1) if d else ""
            w.writerow([n, key, url, title, date[:10], len(page), len(re.findall(pattern, text)),
                        " || ".join(windows(text, pattern))])


if __name__ == "__main__":
    assert windows("x" * 300 + "Sierra Club" + "y" * 300, "Sierra Club")[0].count("Sierra Club") == 1
    assert text_of("<p>a</p><script>b</script><p>c &amp; d</p>").split() == ["a", "c", "&", "d"]
    main(*sys.argv[1:4])
