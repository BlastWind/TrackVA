"""List a TIGER shapefile zip's members and summarize its .dbf (fields, record count, first rows). Reads only; stdlib."""
import struct, sys, zipfile
z = zipfile.ZipFile(sys.argv[1])
for i in z.infolist():
    print(f"{i.file_size:>10}  {i.filename}")
dbf = z.read(next(n for n in z.namelist() if n.endswith(".dbf")))
nrec, hlen, rlen = struct.unpack("<IHH", dbf[4:12])
fields, off = [], 32
while dbf[off] != 0x0D:
    fields.append((dbf[off:off + 11].split(b"\0")[0].decode(), dbf[off + 16]))
    off += 32
print("records:", nrec, "fields:", [f for f, _ in fields])
for r in range(min(3, nrec)):
    rec, p, row = dbf[hlen + r * rlen: hlen + (r + 1) * rlen], 1, {}
    for name, ln in fields:
        row[name] = rec[p:p + ln].decode("latin-1").strip(); p += ln
    print(row)
