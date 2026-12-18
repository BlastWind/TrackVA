"""Fetch one URL to a file with Python's TLS stack (used where system curl's TLS fails). Usage: fetch_url.py URL OUTFILE"""
import ssl, sys, urllib.request
req = urllib.request.Request(sys.argv[1], headers={"User-Agent": "research-client"})
with urllib.request.urlopen(req, timeout=40) as r:
    body = r.read()
    print(r.status, len(body), r.geturl(), r.headers.get("Content-Type"))
open(sys.argv[2], "wb").write(body)
