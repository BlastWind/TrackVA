"""Count History.csv action 'shapes' (digits and committee names masked) and whether a vote ref id is attached.
Usage: python3 -I history_shapes.py History.csv [top_n]"""
import collections, csv, re, sys

def shape(desc):
    d = re.sub(r"\(.*?\)", "(..)", desc)
    d = re.sub(r"\d+", "#", d)
    d = re.sub(r"(Committee on|Committee for|sub:|to) [A-Z][\w,' -]*", r"\1 <X>", d)
    return d[:70]

rows = list(csv.reader(open(sys.argv[1], encoding="latin-1", newline="")))[1:]
c = collections.Counter((shape(r[2]), bool(r[3].strip())) for r in rows if len(r) >= 4)
print("rows", len(rows), "with refid", sum(1 for r in rows if len(r) >= 4 and r[3].strip()))
for (s, has), n in c.most_common(int(sys.argv[2]) if len(sys.argv) > 2 else 60):
    print(f"{n:6d} ref={'Y' if has else 'N'} {s}")
