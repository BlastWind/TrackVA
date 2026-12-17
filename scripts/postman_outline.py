"""Print an outline of a Postman documenter collection JSON: intro text, then folder / METHOD url [auth] per request.
Usage: python3 -I postman_outline.py collection.json"""
import html, json, re, sys

def strip(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()

def walk(items, path):
    for it in items:
        if "item" in it:
            print(f"\n## {'/'.join(path + [it['name']])}  {strip(it.get('description'))[:300]}")
            walk(it["item"], path + [it["name"]])
        else:
            r = it.get("request", {})
            url = r.get("url", {})
            raw = url.get("raw", url) if isinstance(url, dict) else url
            auth = (r.get("auth") or {}).get("type", "inherit")
            hdr = ",".join(h.get("key", "") for h in r.get("header", []) if isinstance(h, dict))
            print(f"- {r.get('method')} {raw} | auth={auth} hdr={hdr} | {strip(r.get('description'))[:200]}")

d = json.load(open(sys.argv[1]))
print(strip(d["info"].get("description")))
print("top-level auth:", json.dumps(d.get("auth"))[:300])
print("variables:", [v.get("key") for v in d.get("variable", [])])
walk(d.get("item", []), [])
