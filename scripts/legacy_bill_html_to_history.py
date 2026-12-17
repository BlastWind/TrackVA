"""Parse legacy LIS bill summary pages (legp604.exe?SSS+sum+BILL) into history rows and tally committee-stage actions.
Usage: python3 -I legacy_bill_html_to_history.py <html_dir> <out.csv>
shortcut: regex over a fixed 2016-era page layout, switch to html.parser if pages vary."""
import collections, csv, glob, html, os, re, sys

src, out = sys.argv[1:3]
rows, tally = [], collections.Counter()
for path in sorted(glob.glob(os.path.join(src, "[HS]B*.html"))):
    page = open(path, encoding="latin-1").read()
    bill = os.path.basename(path)[:-5]
    m = re.search(r"<h4>HISTORY</h4>(.*?)</ul>", page, re.S)
    if not m:
        continue
    for li in re.findall(r"<li>(.*?)</li>", m.group(1), re.S):
        link = re.search(r'href="([^"]+)"', li)
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", li))).replace("\xa0", " ").strip()
        date, _, desc = text.partition(" ")
        desc = desc.strip()
        href = link.group(1) if link else ""
        is_vote = "+vot+" in href
        sub = "Subcommittee" in desc
        stage = None
        if re.match(r"^(House|Senate): Subcommittee (recommends|failed)", desc):
            stage = "subcommittee"
        elif re.match(r"^(House|Senate): (Reported from|Failed to report|Passed by indefinitely in|Tabled in|Continued to \d+ in|Stricken (from docket by|at request of [Pp]atron in)|Rereferred from)", desc):
            stage = "committee"
        if stage and "recommends referring" not in desc:
            kind = "named_roll_call_link" if is_vote else "voice_vote" if "voice vote" in desc.lower() else "tally_no_link" if re.search(r"\d+-Y", desc) else "no_vote_shown"
            tally[(desc.split(":")[0], stage, kind)] += 1
        rows.append([bill, date, desc, href, stage or ""])
w = csv.writer(open(out, "w", newline=""))
w.writerow(["bill", "date", "description", "link", "committee_stage"])
w.writerows(rows)
print("bills parsed:", len({r[0] for r in rows}), "history rows:", len(rows))
for k in sorted(tally):
    print(f"{tally[k]:4d}  {' / '.join(k)}")
