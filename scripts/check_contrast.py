"""Self-check: every text/ground pair in design-system/project/tokens.json meets WCAG contrast in every theme."""
import json, sys

def lum(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

# (foreground, background, minimum ratio)
PAIRS = [
    ("ink", "ground", 4.5), ("ink", "surface", 4.5), ("ink", "surface-sunk", 4.5),
    ("ink-muted", "ground", 4.5), ("ink-muted", "surface", 4.5), ("ink-muted", "surface-sunk", 4.5),
    ("accent", "ground", 4.5), ("accent", "surface", 4.5), ("on-accent", "accent", 4.5),
    ("end-a", "ground", 4.5), ("end-a", "surface", 4.5), ("on-end-a", "end-a", 4.5),
    ("end-b-text", "ground", 4.5), ("end-b-text", "surface", 4.5), ("on-end-b", "end-b", 4.5),
    ("end-a", "end-b", 3.0),  # told apart by lightness, not hue alone
    ("border-control", "ground", 3.0), ("border-control", "surface", 3.0),
]

tokens = {t["name"]: t["value"] for t in json.load(open(sys.argv[1]))["color"]["tokens"]}
bad = 0
for theme in ("light", "dark"):
    for fg, bg, need in PAIRS:
        r = ratio(tokens[fg][theme], tokens[bg][theme])
        if r < need:
            bad += 1
            print(f"FAIL {theme}: {fg} on {bg} = {r:.2f}, needs {need}")
print("all pairs pass" if not bad else f"{bad} failing")
sys.exit(1 if bad else 0)
