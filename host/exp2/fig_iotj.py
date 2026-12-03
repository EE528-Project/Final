"""Figures for main_iotj.tex (2026-12-03): OBS bytes (X116b, X120), catalog lookups (X117, X117b), right-whale retrieval (X125, X126).

    cd host && python3 -P exp2/fig_iotj.py            # -> paper/journal/figs/fig_obs_bytes.pdf, fig_lookups.pdf, fig_retrieval.pdf
    cd host && python3 -P exp2/fig_iotj.py retrieval  # only fig_retrieval.pdf
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import ieee_style as S  # noqa: E402

ROOT = _p.Path(__file__).resolve().parents[2]
RES, FIG = ROOT / "results", ROOT / "paper" / "journal" / "figs"
NAMES = {"D2p": "streaming", "R2w": "page-local", "GLs": "fixed-start warm-up"}


def envelope(g):
    g = g.sort_values("bytes")
    return g.bytes.to_numpy(float), np.maximum.accumulate((g.tp / g.n_truth).to_numpy(float))


def obs_bars():
    """Bytes at held-out recall 0.95 (% of raw) per station and start, from the registered OBS curve files."""
    from sm13 import held_out, at95
    sets = [("X116b_curves.csv.gz", "Cascadia")] + ([("X120_curves.csv.gz", "Alaska")] if (RES / "X120_curves.csv.gz").exists() else [])
    labels, vals = [], {d: [] for d in NAMES}
    for f, tag in sets:
        df = pd.read_csv(RES / f)
        df = df[df.n_truth > 0].copy()
        df["recall"] = df.tp / df.n_truth.clip(lower=1)
        df["rho"] = df.bytes / df.ideal.clip(lower=1)
        units = sorted(df.group.unique())
        raw = {u: 2.0 * df[df.group == u].n.iloc[0] for u in units}
        for d in NAMES:
            a = held_out(df, d, at95)
            vals[d] += [100 * a[i] / raw[u] for i, u in enumerate(units)]
        labels += units
    S.setup("paper")
    fig, ax = S.figure(7.16 if len(labels) > 4 else 3.5, 1.8)
    x = np.arange(len(labels))
    w = 0.27
    fills = [(S.BLACK, ""), (S.CYAN, ""), (S.SAND, "////")]
    for i, d in enumerate(NAMES):
        c, h = fills[i]
        v = np.array(vals[d], float)
        ax.bar(x + (i - 1) * w, np.where(np.isnan(v), np.nan, v), w, color=c if i else "#404040", edgecolor=S.BLACK,
               lw=0.6, hatch=h, label=NAMES[d])
        for j in np.flatnonzero(np.isnan(v)):
            ax.text(x[j] + (i - 1) * w, 0.003, "n.r.", ha="center", va="bottom", fontsize=6, rotation=90)
    ax.set_yscale("log")
    ax.set_xticks(x, labels, fontsize=7)
    ax.tick_params(axis="x", which="minor", bottom=False, top=False)
    ax.set_ylabel("Bytes at recall 0.95 (% of raw)")
    S.place_legend([ax])
    S.save(fig, FIG / "fig_obs_bytes.pdf")


def lookups():
    S.setup("paper")
    fig, ax = S.figure(3.5, 1.9)
    labels = ["fixed trigger", "page-local", "warm-up", "streaming", "write-time log"]
    a = [13 / 45, 38 / 45, 42 / 45, 42 / 45, 41 / 45]           # X117 (registered set): counts from X117_events
    b = [25 / 83, 69 / 83, 71 / 83, 72 / 83, np.nan]           # X117b (replication)
    x = np.arange(len(labels))
    w = 0.38
    ax.bar(x - w / 2, a, w, color=S.CYAN, edgecolor=S.BLACK, lw=0.6, label="3 weeks, 45 eq. (registered)")
    ax.bar(x + w / 2, np.nan_to_num(b), w, color=S.SAND, edgecolor=S.BLACK, lw=0.6, hatch="////",
           label="1 week, 83 eq. (replication)")
    ax.set_xticks(x, labels, fontsize=7)
    ax.tick_params(axis="x", which="minor", bottom=False, top=False)
    ax.set_ylim(0, 1.0)
    ax.set_ylabel("Visible earthquakes picked")
    S.place_legend([ax])
    S.save(fig, FIG / "fig_lookups.pdf")


def retrieval():
    """Right-whale hours confirmed within 24 h at the field 8 kB/h cap (N items per 2-h session), per policy and data set."""
    import json
    pols = ["F", "R1", "D", "S0", "S"]
    names = ["time order\n(current)", "on-board\nrank", "stored,\ntime order", "stored,\nrank", "stored, rank,\nreview"]
    r5 = pd.DataFrame([json.loads(l) for l in open(RES / "X125_rows.jsonl")])
    r5 = r5[(r5.Nlab == "N") & r5.pol.isin(pols)]
    dev = r5[r5.unit == "DCLDE week (dev)"].set_index("pol")
    con = r5[r5.unit != "DCLDE week (dev)"].groupby("pol")[["conf_det", "detectable"]].sum()
    r6 = pd.DataFrame([json.loads(l) for l in open(RES / "X126_rows.jsonl")])
    r6 = r6[(r6.Nlab == "N") & r6.pol.isin(pols)].groupby("pol")[["conf", "detectable"]].sum()
    sets = [("2009 week, 1 site (development)", [dev.conf_det[p] / dev.detectable[p] for p in pols], (S.BLACK, "")),
            ("2008-18, 6 sites (confirmation)", [con.conf_det[p] / con.detectable[p] for p in pols], (S.CYAN, "")),
            ("2019, 5 recorders x 15 days (re-test)", [r6.conf[p] / r6.detectable[p] for p in pols], (S.SAND, "////"))]
    S.setup("paper")
    fig, ax = S.figure(3.5, 2.5)
    x = np.arange(len(pols))
    w = 0.27
    for i, (lab, v, (c, h)) in enumerate(sets):
        ax.bar(x + (i - 1) * w, v, w, color=c if i else "#404040", edgecolor=S.BLACK, lw=0.6, hatch=h, label=lab)
    ax.set_xticks(x, names, fontsize=6)
    ax.tick_params(axis="x", which="minor", bottom=False, top=False)
    ax.set_ylim(0.5, 1.0)
    ax.set_ylabel("Hours confirmed within 24 h")
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, loc="outside upper center", ncol=1)     # above the plot: the y range stays 0.5-1.0
    S.save(fig, FIG / "fig_retrieval.pdf")


if __name__ == "__main__":
    if len(_s.argv) > 1 and _s.argv[1] == "retrieval":
        retrieval()
    else:
        obs_bars()
        lookups()
        retrieval()
