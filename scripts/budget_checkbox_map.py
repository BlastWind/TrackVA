"""Print spreadsheet-checkbox id -> amendment section for a saved budget amendments index page."""
import re, sys
t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
for m in re.finditer(r"id='(\d+)' class='amdmtCheckbox", t):
    seg = t[m.end():m.end() + 600]
    href = re.search(r"href='(/amendments?/[^']+)'", seg)
    print(m.group(1), href.group(1) if href else "?")
