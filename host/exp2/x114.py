"""X114 (SPEC/experiments.md X114, fixed before computing): S2 link share of the event list on C1 curves.

    cd host && python3 -P exp2/x114.py      # -> results/X114_link_share.md
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
from sm13 import at95  # noqa: E402
from x13 import ROOT  # noqa: E402

RES = ROOT / "results"
SBD, DIAL = 72 / 8, 4e6 / 8          # list entries per day per stream (20 % of 360 B and of 20 MB)
SETS = [("Iliamna VT", RES / "smoke" / "SM13c_curves.csv.gz", None, 50, ["D2p", "R2w", "GLs"]),
        ("HARP earthquakes", RES / "X112_eq_curves.csv.gz", None, 50, ["D2p", "R2w", "GLs"]),
        ("HARP blue whale", RES / "X113_curves.csv.gz", "wh|w", 500, ["D2p"])]


def m_at95(g):
    """Candidates at recall 0.95 (log-linear over the recall envelope ordered by bytes); nan if not reached."""
    g = g.sort_values("bytes")
    r = np.maximum.accumulate(g.recall.to_numpy())
    m = g.M.to_numpy().astype(float)
    ok = m > 0
    r, m = r[ok], m[ok]
    if len(r) == 0 or r.max() < 0.95:
        return np.nan
    i = np.searchsorted(r, 0.95)
    return m[0] if i == 0 else float(np.exp(np.interp(0.95, r[i - 1:i + 1], np.log(m[i - 1:i + 1]))))


def held_m(d, det):
    gd = d[d.det == det]
    units = sorted(d.group.unique())
    tb = {(s_, u): at95(g) for (s_, u), g in gd.groupby(["struct", "group"])}
    tm = {(s_, u): m_at95(g) for (s_, u), g in gd.groupby(["struct", "group"])}
    structs = sorted({s_ for s_, _ in tb})
    out = []
    for u in units:
        sc = {s_: np.nanmean([tb[(s_, w)] for w in units if w != u]) for s_ in structs
              if not np.all(np.isnan([tb[(s_, w)] for w in units if w != u]))}
        out.append(tm.get((min(sc, key=lambda k: (sc[k], k)), u), np.nan) if sc else np.nan)
    return np.array(out), units


def main():
    L = ["# X114: S2 link share of the event list on C1 curves (2026-12-03, confirmatory)", "",
         f"Link shares (20 % of the daily budget, 8 B per list entry): Iridium SBD {SBD:.0f} entries/day/stream, "
         f"Iridium dial-up {DIAL:.0f}. (a) candidates/day at held-out recall 0.95 (structure from the other groups); "
         "(b) best recall with <= 9 candidates/day (in-sample upper bound, group mean).", "",
         "| data | detector | groups | (a) candidates/day per group | (a) list KB/day max | (a) fits dial-up | (b) recall at SBD share |",
         "|---|---|---|---|---|---|---|"]
    p1, p2 = True, {}
    for name, f, det_key, fs, dets in SETS:
        d = pd.read_csv(f)
        if det_key:
            d = d[d.det == det_key].copy()
            d["det"] = "D2p"
            keep = d.groupby("group").n_truth.first()
            d = d[d.group.isin(keep[keep >= 10].index)]
        else:
            keep = d.groupby("group").n_truth.max()
            d = d[d.group.isin(keep[keep >= 3].index)]
        d = d.copy()
        d["recall"] = d.tp / d.n_truth.clip(lower=1)
        days = d.groupby("group").n.first() / fs / 86400.0
        d["per_day"] = d.M / d.group.map(days)
        for det in dets:
            m, units = held_m(d, det)
            pdays = np.array([days[u] for u in units])
            a = m / pdays
            reached = ~np.isnan(a)
            fits = bool(np.all(a[reached] <= DIAL)) if reached.any() else None
            if reached.any() and not fits:
                p1 = False
            gd = d[(d.det == det) & (d.per_day <= SBD)]
            b = [gd[gd.group == u].recall.max() if (gd.group == u).any() else np.nan for u in units]
            lo = [d[(d.det == det) & (d.group == u)].per_day.min() for u in units]
            p2.setdefault(name, []).append(float(np.mean(b)) if not np.any(np.isnan(b)) else np.nan)
            L.append(f"| {name} | {det} | {len(units)} | " + ", ".join("not reached" if np.isnan(v) else f"{v:.0f}" for v in a) +
                     f" | {np.nanmax(a) * 8 / 1e3 if reached.any() else float('nan'):.1f} | "
                     f"{'-' if fits is None else ('yes' if fits else 'no')} | " +
                     ("not reached (fewest candidates/day on the k grid: " + ", ".join(f"{v:.0f}" for v in lo) + ")"
                      if np.any(np.isnan(b)) else f"{np.mean(b):.3f}") + " |")
    il = np.mean(p2["Iliamna VT"])
    hr = max(np.mean(p2["HARP earthquakes"]), np.mean(p2["HARP blue whale"]))
    q2 = None if (np.isnan(il) or np.isnan(hr)) else (il >= 0.5 and hr < 0.5)
    L += ["", "## Decisions (fixed before computing)", "",
          f"- P1 (every reached recall-0.95 point fits the dial-up share): **{'supported' if p1 else 'not supported'}**",
          f"- P2 (recall at the SBD share >= 0.5 on Iliamna, < 0.5 on HARP): Iliamna {il:.3f}, HARP max {hr:.3f} -> "
          f"**{'not judged (the SBD share lies outside the measured k range, k <= 6; no extrapolation)' if q2 is None else ('supported' if q2 else 'not supported')}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X114_link_share.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
