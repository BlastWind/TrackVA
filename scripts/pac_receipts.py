"""Sum "Contributions Received" per calendar year from saved cfreports committee pages.

Usage: python3 -I pac_receipts.py OUT_CSV COMMITTEE_PAGE.html [...]
A period is counted in the year it ends. Where a period was amended, the page
lists the newest filing first, so the first row seen for a period is kept.
"""
import csv
import html
import re
import sys

ROW = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)
PERIOD = re.compile(r"(\d\d/\d\d/\d{4}) to (\d\d/\d\d/(\d{4}))")
MONEY = re.compile(r"\$([\d,]+\.\d\d)")
TITLE = re.compile(r"Reports for (.*?)\s*\((PAC-[\d-]+)\)", re.S)


def receipts_by_year(page):
    seen, totals = set(), {}
    live = re.sub(r"<!--.*?-->", "", page, flags=re.S)  # page has a commented-out disbursements cell
    for block in ROW.findall(live):
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", block)))
        period, money = PERIOD.search(text), MONEY.findall(text)
        if not period or not money or period.group(0) in seen:
            continue
        seen.add(period.group(0))
        year = period.group(3)
        totals[year] = totals.get(year, 0.0) + float(money[0].replace(",", ""))
    return totals


def main(out_csv, pages):
    years = ["2023", "2024", "2025", "2026"]
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["committee_name", "committee_id"] + ["receipts_" + y for y in years])
        for path in pages:
            page = open(path, encoding="utf-8", errors="replace").read()
            title = TITLE.search(page)
            assert title, "no committee title in " + path
            totals = receipts_by_year(page)
            name = html.unescape(re.sub(r"\s+", " ", title.group(1)))
            w.writerow([name, title.group(2)] + [round(totals.get(y, 0.0)) for y in years])


if __name__ == "__main__":
    # self-check on the amendment rule and the commented-out cell
    _t = ("<tr><td>01/01/2025 to 03/31/2025</td><td>1</td><!-- $9.00 --><td>$10.00</td><td>$5.00</td></tr>"
          "<tr><td>01/01/2025 to 03/31/2025</td><!-- x --><td>$7.00</td><td>$5.00</td></tr>")
    assert receipts_by_year(_t) == {"2025": 10.0}
    main(sys.argv[1], sys.argv[2:])
