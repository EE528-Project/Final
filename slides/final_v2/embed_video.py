"""Embed a video into one page of the deck PDF, so it plays inside the PDF (no separate player).

PDF standard Screen annotation with a Rendition action (PDF 1.5, ISO 32000-1 sec. 12.6.4.13, 13.2): the mp4 is stored
in the file as an embedded stream; the video plays when the page opens and again on a click. The same mp4 is also
listed as a PDF attachment, so a viewer that cannot play it can still open it. Written with qpdf's JSON update
(qpdf >= 11), no extra Python packages.

    python3 embed_video.py deck.pdf page_index x y w h video.mp4 out.pdf     (x, y, w, h in inches from top left)
"""
import base64
import json
import subprocess
import sys
import tempfile
from pathlib import Path

SLIDE_W_IN = 13.333


def embed(pdf, page_index, box_in, video, out):
    pdf, video, out = Path(pdf), Path(video), Path(out)
    full = json.loads(subprocess.run(["qpdf", "--json-output=2", "--json-stream-data=none", str(pdf), "-"],
                                     check=True, capture_output=True).stdout)
    objs = full["qpdf"][1]
    trailer = objs["trailer"]["value"]
    size = int(trailer["/Size"])
    pages = json.loads(subprocess.run(["qpdf", "--json=2", "--json-key=pages", str(pdf)], check=True,
                                      capture_output=True).stdout)["pages"]
    pref = pages[page_index]["object"]                        # "12 0 R"
    page = objs[f"obj:{pref}"]["value"]
    x0, y0, x1, y1 = (float(v) for v in page["/MediaBox"])
    k = (x1 - x0) / SLIDE_W_IN                                # points per inch of the slide
    x, y, w, h = box_in
    rect = [x0 + x * k, y1 - (y + h) * k, x0 + (x + w) * k, y1 - y * k]

    E, F, ACT, A = (f"{size + i} 0 R" for i in range(4))
    data = video.read_bytes()
    name = f"u:{video.name}"
    new = {
        f"obj:{E}": {"stream": {"dict": {"/Type": "/EmbeddedFile", "/Subtype": "/video#2fmp4",
                                         "/Params": {"/Size": len(data)}},
                                "data": base64.b64encode(data).decode()}},
        f"obj:{F}": {"value": {"/Type": "/Filespec", "/F": name, "/UF": name, "/Desc": "u:FPGA demo video",
                               "/EF": {"/F": E}}},
        f"obj:{ACT}": {"value": {"/Type": "/Action", "/S": "/Rendition", "/OP": 0, "/AN": A,
                                 "/R": {"/Type": "/Rendition", "/S": "/MR", "/N": "u:FPGA demo",
                                        "/C": {"/Type": "/MediaClip", "/S": "/MCD", "/N": "u:FPGA demo",
                                               "/CT": "u:video/mp4", "/D": F, "/P": {"/TF": "u:TEMPACCESS"}},
                                        "/P": {"/Type": "/MediaPlayParams", "/BE": {"/C": True}}}}},
        f"obj:{A}": {"value": {"/Type": "/Annot", "/Subtype": "/Screen", "/Rect": rect, "/P": pref, "/F": 4,
                               "/T": "u:FPGA demo", "/Contents": "u:FPGA demo video: click to play",
                               "/Border": [0, 0, 0], "/A": ACT, "/AA": {"/PO": ACT}}},
    }
    annots = page.get("/Annots", [])
    if isinstance(annots, str):                               # indirect array
        annots = list(objs[f"obj:{annots}"]["value"])
    page = dict(page, **{"/Annots": annots + [A]})
    new[f"obj:{pref}"] = {"value": page}

    root = trailer["/Root"]
    cat = dict(objs[f"obj:{root}"]["value"])
    names = cat.get("/Names", {})
    if isinstance(names, str):
        names = dict(objs[f"obj:{names}"]["value"])
    names = dict(names, **{"/EmbeddedFiles": {"/Names": [name, F]}})
    cat["/Names"] = names
    new[f"obj:{root}"] = {"value": cat}

    upd = {"qpdf": [{"jsonversion": 2, "pushedinheritedpageresources": False, "calledgetallpages": False,
                     "maxobjectid": size + 3}, new]}
    with tempfile.TemporaryDirectory() as d:
        j = Path(d, "upd.json")
        j.write_text(json.dumps(upd))
        subprocess.run(["qpdf", str(pdf), f"--update-from-json={j}", str(out)], check=True)
    subprocess.run(["qpdf", "--check", str(out)], check=True, capture_output=True)
    return rect


if __name__ == "__main__":
    a = sys.argv[1:]
    print(embed(a[0], int(a[1]), tuple(float(v) for v in a[2:6]), a[6], a[7]))
