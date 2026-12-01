"""Extract selected members of the BioDCASE zip by HTTP range (stored or deflated), into OUT/<split>/<site>/."""
import json, sys, urllib.request, struct, zlib, os
d, outdir, sites = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
r = json.load(open(d + "/rec.json")); url = [f for f in r["files"] if f["key"].endswith(".zip")][0]["links"]["self"]
cd = json.load(open(d + "/cd.json"))
def member(off, comp):
    q = urllib.request.Request(url, headers={"Range": f"bytes={off}-{off+30+1024+comp}", "User-Agent": "curl/8"})
    b = urllib.request.urlopen(q, timeout=300).read()
    meth = struct.unpack("<H", b[8:10])[0]; n, e = struct.unpack("<HH", b[26:30])
    data = b[30+n+e:30+n+e+comp]
    return data if meth == 0 else zlib.decompress(data, -15)
tot = 0
for name, comp, unc, off in cd:
    parts = name.split("/")
    if len(parts) < 4 or name.endswith("/"): continue
    site = parts[3] if parts[2] == "audio" else parts[3].replace(".csv", "")
    if site not in sites: continue
    dst = os.path.join(outdir, parts[1], parts[2], *( [parts[3], parts[4]] if parts[2] == "audio" else [parts[3]] ))
    if os.path.exists(dst) and os.path.getsize(dst) == unc: continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    data = member(off, comp)
    assert len(data) == unc, name
    open(dst, "wb").write(data); tot += comp
print("fetched", round(tot / 1e9, 3), "GB")
