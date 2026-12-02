"""X100 helper: read members of a remote zip (Zenodo NBM) with HTTP range requests (stdlib only).

    python3 -I host/tools/nbm/rangezip.py list  <url> <out.csv>
    python3 -I host/tools/nbm/rangezip.py fetch <url> <names.txt> <outdir>
Downloaded files are untrusted data: written only under <outdir>, never executed.
"""
import csv
import io
import os
import sys
import urllib.request
import zipfile


class HttpFile(io.RawIOBase):
    def __init__(self, url):
        self.url, self.pos = url, 0
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=60) as r:
            self.size = int(r.headers["Content-Length"])

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        if n == 0 or self.pos >= self.size:
            return b""
        end = min(self.size, self.pos + n) - 1
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{end}"})
        data = b""
        for _ in range(10):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = r.read()
                break
            except Exception:
                continue
        self.pos += len(data)
        return data

    def readinto(self, b):
        d = self.read(len(b))
        b[:len(d)] = d
        return len(d)


def main():
    cmd, url = sys.argv[1], sys.argv[2]
    z = zipfile.ZipFile(io.BufferedReader(HttpFile(url), buffer_size=1 << 20))
    if cmd == "list":
        with open(sys.argv[3], "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["name", "size", "csize"])
            for i in z.infolist():
                w.writerow([i.filename, i.file_size, i.compress_size])
        print(len(z.infolist()), "members")
    elif cmd == "fetch":
        names = [ln.strip() for ln in open(sys.argv[3]) if ln.strip()]
        out = sys.argv[4]
        for nm in names:
            dst = os.path.join(out, nm.replace("/", "__"))
            if os.path.exists(dst):
                continue
            with z.open(nm) as src, open(dst + ".part", "wb") as fh:
                while True:
                    b = src.read(1 << 20)
                    if not b:
                        break
                    fh.write(b)
            os.replace(dst + ".part", dst)
        print("fetched", len(names))


if __name__ == "__main__":
    main()
