"""Extract selected members of a large remote zip with HTTP range requests (no full download).

    python3 -I host/tools/zip_range_extract.py URL OUTDIR REGEX [--list]

Members whose name matches REGEX are written to OUTDIR/<last two path parts>. Used for the DCASE 2024 Task 5
development set (21.9 GB) to take only the PB and PB24 validation subsets (X57).
"""

import io
import os
import re
import shutil
import sys
import urllib.request
import zipfile

UA = {"User-Agent": "range-zip-extract/1.0"}


class HttpRangeFile(io.RawIOBase):
    def __init__(self, url):
        req = urllib.request.Request(url, headers={**UA, "Range": "bytes=0-0"})
        with urllib.request.urlopen(req) as r:
            cr = r.headers.get("Content-Range", "")
            if r.status != 206 or "/" not in cr:
                raise SystemExit(f"server does not answer range requests (status {r.status})")
            self.size = int(cr.rsplit("/", 1)[1])
            self.url = r.geturl()
        self.pos = 0

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos

    def readinto(self, b):
        n = len(b)
        if n == 0 or self.pos >= self.size:
            return 0
        end = min(self.pos + n, self.size) - 1
        for attempt in range(5):
            try:
                req = urllib.request.Request(self.url, headers={**UA, "Range": f"bytes={self.pos}-{end}"})
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = r.read()
                break
            except OSError:
                if attempt == 4:
                    raise
        m = len(data)
        b[:m] = data
        self.pos += m
        return m


def main():
    url, outdir, pat = sys.argv[1], sys.argv[2], re.compile(sys.argv[3])
    f = io.BufferedReader(HttpRangeFile(url), buffer_size=8 << 20)
    z = zipfile.ZipFile(f)
    sel = [i for i in z.infolist() if pat.search(i.filename) and not i.is_dir()]
    for i in sel:
        print(f"{i.file_size:>12,} {i.compress_size:>12,} {i.filename}", flush=True)
    if "--list" in sys.argv:
        return
    for i in sel:
        rel = os.path.join(*i.filename.split("/")[-2:])
        dst = os.path.join(outdir, rel)
        if os.path.exists(dst) and os.path.getsize(dst) == i.file_size:
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with z.open(i) as src, open(dst + ".part", "wb") as out:
            shutil.copyfileobj(src, out, 8 << 20)
        os.replace(dst + ".part", dst)
        print(f"done {rel}", flush=True)


if __name__ == "__main__":
    main()
