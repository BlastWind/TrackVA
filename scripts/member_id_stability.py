"""Compare member IDs between a legacy member-list HTML page (old session) and a Members.csv (recent session).
Usage: python3 -I member_id_stability.py <MBR.HTM> <Members.csv>"""
import csv, html, re, sys

old = {}
for mid, name in re.findall(r'\+mbr\+([HS]\d+)"[^>]*>([^<]+)<', open(sys.argv[1], encoding="latin-1").read()):
    old[mid[0] + str(int(mid[1:]))] = re.sub(r"\s+", " ", html.unescape(name)).strip()
new = {}
for r in list(csv.reader(open(sys.argv[2], encoding="latin-1")))[1:]:
    new[r[1][0] + str(int(r[1][1:]))] = r[2].strip()
both = sorted(set(old) & set(new), key=lambda k: (k[0], int(k[1:])))
surname = lambda s: re.split(r"[ ,]", s.replace("Delegate ", "").replace("Senator ", ""))[0].lower()
same = [k for k in both if surname(old[k]) in new[k].lower() or surname(new[k]) in old[k].lower()]
print(f"old members {len(old)}, new members {len(new)}, IDs in both {len(both)}, of which same surname {len(same)}")
for k in both:
    if k not in same:
        print("  ID reused or name changed:", k, "|", old[k], "|", new[k])
# same person, different ID (chamber change): match on 'Surname, First' prefix across different IDs
key = lambda s: re.sub(r"[^a-z, ]", "", s.lower())[:14]
oldn = {key(v): k for k, v in old.items()}
for k, v in new.items():
    o = oldn.get(key(v))
    if o and o != k:
        print("  same name, different ID:", o, old[o], "->", k, v)
print("examples kept:", [(k, old[k], new[k]) for k in same[:5]])
