"""X154 (SPEC/experiments.md X154, fixed before download): the X153 code on the next 63 days of NRS02 and NRS04,
three 21-day blocks per site, to judge the distant-P picks.

    cd host && python3 -P exp2/x154.py convert <block> | a <block> | b <block> | report
"""
import sys as _s, pathlib as _p, json
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import x153

NRS02 = dict(lat=50.20075, lon=-145.09797, depth=475, bottom=4223)
NRS04 = dict(lat=22.33, lon=-157.67, depth=900, bottom=4790)
BLOCKS = {
    "NRS02b1": dict(NRS02, start="2019-09-02T00:00:00"), "NRS02b2": dict(NRS02, start="2019-09-23T00:00:00"),
    "NRS02b3": dict(NRS02, start="2019-10-14T00:00:00"), "NRS04b1": dict(NRS04, start="2017-09-03T00:00:00"),
    "NRS04b2": dict(NRS04, start="2017-09-24T00:00:00"), "NRS04b3": dict(NRS04, start="2017-10-15T00:00:00"),
}
x153.SITES = BLOCKS
x153.OUTD = x153.RES / "x154"
RD = x153.RD


def report():
    import pandas as pd, numpy as np
    import x137
    OUTD = x153.OUTD
    L = ["# X154: NRS02 / NRS04, next 63 days (three 21-day blocks each) — J and distant-P picks (registered)", ""]
    masks = {}
    for b in BLOCKS:
        f = RD / b.lower() / f"{b}_mask.npy"
        if f.exists():
            masks[b] = 1 - np.load(f).mean(); L.append(f"- {b}: masked share {masks[b]:.3f}")
    L += ["", "## (a) J, eps 0.005, streaming vs fixed-start schedule (m = 2, s = L), one-to-one 1 s", "",
          "| block | configs | J median | J min | share J >= 0.95 |", "|---|---|---|---|---|"]
    a1, a2 = [], []
    for b in BLOCKS:
        f = OUTD / f"X131_rows_{b}_e0.005.jsonl"
        if not f.exists():
            continue
        df, g = x137.jtab(f)
        L.append(f"| {b} | {len(g)} | {g.J.median():.4f} | {g.J.min():.4f} | {(g.J >= 0.95).mean():.2f} |")
        a1.append(g.J.median() >= 0.99); a2.append((g.J >= 0.95).mean() >= 0.90)
    L += ["", "## (b) distant P (M >= 5.0, 30-95 deg, 1-10 Hz, SNR 3)", ""]

    def btab(t, label):
        out = []; res = {}
        nvis = t.groupby(["tag", "unit", "eid"]).ngroups
        for eps, g in t.groupby("eps"):
            s, f_ = g.p_str.notna(), g.p_fix.notna()
            hs = g[s]
            same = (hs.p_str == hs.p_fix).mean() if len(hs) else float("nan")
            det = (s == f_).mean(); both = (s & f_).sum() / max(1, (s | f_).sum())
            out.append(f"- {label}, eps {eps:g}: visible P {nvis}; rows {len(g)}; streaming detected {int(s.sum())} "
                       f"({s.mean():.3f}); fixed detected {int(f_.sum())}; same sample {same:.3f}; "
                       f"detection agreement {det:.4f}; both / either {both:.4f}")
            if eps == 0.005:
                res = dict(b1=same, b2=det, b3=both)
        return out, nvis, res
    fs = [f for f in OUTD.glob("tele_*.jsonl") if f.stat().st_size]
    nvis, b = 0, {}
    if fs:
        t = pd.concat([pd.DataFrame([json.loads(l) for l in open(f)]) for f in fs])
        for blk, g in t.groupby("tag"):
            L.append(f"- {blk}: visible P {g.groupby(['unit', 'eid']).ngroups}")
        out, nvis, b = btab(t, "new blocks pooled"); L += out
        old = [f for f in (x153.RES / "x153").glob("tele_*.jsonl") if f.stat().st_size]
        if old:
            t2 = pd.concat([t] + [pd.DataFrame([json.loads(l) for l in open(f)]) for f in old])
            out, _, _ = btab(t2, "with the X153 window (report only)"); L += out
    gate = all(v <= 0.10 for v in masks.values()) and len(masks) == len(BLOCKS)
    L += ["", "## Decisions (fixed before download)", "",
          f"- gate mask <= 10 % each block: {'met' if gate else 'NOT met'}; B judged only if visible P >= 20: {nvis}",
          f"- A1 (J median >= 0.99, each block): {sum(a1)} / {len(a1)} -> **{'supported' if len(a1) == 6 and all(a1) else 'not supported'}**",
          f"- A2 (share J >= 0.95 >= 0.90, each block): {sum(a2)} / {len(a2)} -> **{'supported' if len(a2) == 6 and all(a2) else 'not supported'}**"]
    if nvis >= 20 and b:
        L += [f"- B1 (same sample >= 0.95): {b['b1']:.3f} -> **{'supported' if b['b1'] >= 0.95 else 'not supported'}**",
              f"- B2 (detection agreement >= 0.99): {b['b2']:.4f} -> **{'supported' if b['b2'] >= 0.99 else 'not supported'}**",
              f"- B3 (both / either >= 0.95): {b['b3']:.4f} -> **{'supported' if b['b3'] >= 0.95 else 'not supported'}**"]
    else:
        L.append(f"- B: not judgeable (visible P {nvis} < 20)")
    (x153.RES / "X154_nrs_long.md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    cmd = _s.argv[1]
    if cmd == "convert":
        x153.convert(_s.argv[2])
    elif cmd == "a":
        x151, _ = x153._patch(_s.argv[2]); x151.part_a(_s.argv[2], "0.005")
    elif cmd == "b":
        x151, _ = x153._patch(_s.argv[2]); x151.part_b(_s.argv[2])
    elif cmd == "report":
        report()
