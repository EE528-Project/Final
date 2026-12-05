"""Figures for main_iotj.tex (2026-12-03): OBS bytes (X116b, X120), catalog lookups (X117, X117b), right-whale retrieval (X125, X126).

    cd host && python3 -P exp2/fig_iotj.py            # -> paper/journal/figs/fig_obs_bytes.pdf, fig_lookups.pdf, fig_retrieval.pdf
    cd host && python3 -P exp2/fig_iotj.py retrieval  # only fig_retrieval.pdf
    cd host && python3 -P exp2/fig_iotj.py summary    # only fig_summary.pdf (Fig. 1)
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




def _jtable(md, eps="0.005"):
    """(name, J median, J min) rows of a results table '| dep | eps | configs | J median | J min | ...' or '| site | eps | ...'."""
    out = []
    for l in open(RES / md):
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) >= 5 and c[1] == eps:
            out.append((c[0], float(c[3]), float(c[4])))
    return out


def summary():
    """Intent: the fixed start is the start whose answers do not depend on the query (a), at the reads of a continuous
    warm-up and two orders of magnitude below a midnight restart (b), with the streaming trigger's events on the float's
    kind of sensor (c). Sources: X149 (33 of 420 station-days), X152 (8 of 84 deployment-days), X150 rows (reads),
    X151 table and X153 + X154 rows pooled per site (J, eps 0.005, 84 days)."""
    import json
    S.setup("paper")
    fig, ax = S.figure(7.16, 1.85, 1, 3, gridspec_kw=dict(width_ratios=[1.05, 0.8, 1.35]))
    # (a) answers that change after a lost message
    a = ax[0]
    x = np.arange(2); w = 0.36
    cw = [100 * 33 / 420, 100 * 8 / 84]            # X149_consistency.md, X152_catalog.md
    fs = [0.0, 0.0]
    a.bar(x - w / 2, cw, w, color=S.ROSE, edgecolor=S.BLACK, lw=0.6, label="continuous warm-up")
    a.bar(x + w / 2, [0.12, 0.12], w, color=S.BLACK, edgecolor=S.BLACK, lw=0.6, label="fixed start")
    for i in range(2):
        a.text(x[i] - w / 2, cw[i] + 0.3, f"{cw[i]:.1f}", ha="center", va="bottom", fontsize=7)
        a.text(x[i] + w / 2, 0.45, "0", ha="center", va="bottom", fontsize=7)
    a.set_xticks(x, ["lists\n(420 station-days)", "3-station catalogs\n(84 days)"], fontsize=7)
    a.tick_params(axis="x", which="minor", bottom=False, top=False)
    a.set_ylim(0, 14.5)
    a.set_ylabel("Re-queried answers that\ndiffer after a lost message (%)")
    a.legend(loc="upper left", fontsize=6.5)
    a.text(0.97, 0.97, "(a)", transform=a.transAxes, ha="right", va="top")
    # (b) reads per lookup
    b = ax[1]
    r = [json.loads(l) for l in open(RES / "X150_rows.jsonl")]
    sched = np.median([x["reads"] for x in r])
    cwr = np.median([x["q"] + x["L"] + 1 for x in r])
    mid = np.median([x["reads_mid"] for x in r])
    vals = [cwr, sched, mid]
    cols = [S.ROSE, S.BLACK, S.CYAN]
    names = ["continuous\nwarm-up", "fixed\nstart", "midnight\nrestart"]
    xb = np.arange(3)
    b.bar(xb, vals, 0.55, color=cols, edgecolor=S.BLACK, lw=0.6)
    for i, v in enumerate(vals):
        b.text(xb[i], v * 1.25, f"{v:,.0f}" if v >= 10 else f"{v:g}", ha="center", va="bottom", fontsize=7)
    b.set_yscale("log"); b.set_ylim(1, 2e4)
    b.set_xticks(xb, names, fontsize=6.5)
    b.tick_params(axis="x", which="minor", bottom=False, top=False)
    b.set_ylabel("Pages read per lookup\n(median, 23 lookups $\\times$ 12)")
    b.text(0.03, 0.97, "(b)", transform=b.transAxes, ha="left", va="top")
    # (c) event agreement with the streaming trigger
    c = ax[2]
    names = {"X116b": "Cascadia", "X120": "Alaska\nJuly", "X123": "Gorda", "X129bw1": "Alaska\nAug.", "NRS02": "NRS02", "NRS04": "NRS04"}
    rows = _jtable("X151_pressure_j_tele.md")
    import pandas as pd, x137                       # moored hydrophones: X153 window + three X154 blocks, 84 days
    for st in ("NRS02", "NRS04"):
        fs = [RES / "x153" / f"X131_rows_{st}_e0.005.jsonl"] + [RES / "x154" / f"X131_rows_{st}b{i}_e0.005.jsonl" for i in (1, 2, 3)]
        g = pd.concat([x137.jtab(f)[1] for f in fs])
        rows.append((st, float(g.J.median()), float(g.J.min())))
    xc = np.arange(len(rows))
    med = np.array([m for _, m, _ in rows]); lo = np.array([m for _, _, m in rows])
    col = [S.BLACK if n.startswith("X") else S.INDIGO for n, _, _ in rows]
    for i in range(len(rows)):
        c.plot([xc[i], xc[i]], [lo[i], med[i]], color=col[i], lw=1.0)
        c.plot(xc[i], med[i], marker="s" if col[i] == S.BLACK else "o", color=col[i], ms=4)
    c.axhline(0.99, color=S.MID, ls="--", lw=0.8)
    c.text(-0.45, 0.9904, "registered threshold", ha="left", va="bottom", fontsize=6.5, color=S.DARK)
    c.set_ylim(0.988, 1.0045)
    c.set_xlim(-0.6, len(rows) - 0.4)
    c.set_yticks([0.990, 0.995, 1.000]); c.set_yticklabels(["0.990", "0.995", "1.000"])
    c.set_xticks(xc, [names[n] for n, _, _ in rows], fontsize=6.5)
    c.tick_params(axis="x", which="minor", bottom=False, top=False)
    c.set_ylabel("Event agreement $J$\nwith streaming")
    npr = sum(1 for n, _, _ in rows if n.startswith("X"))
    c.text((npr - 1) / 2, 1.0026, "ocean-bottom pressure", ha="center", va="center", fontsize=6.5, color=S.BLACK)
    c.text(npr + (len(rows) - npr - 1) / 2, 1.0026, "moored\nwater column", ha="center", va="center", fontsize=6.5, color=S.INDIGO)
    c.axvline(npr - 0.5, color=S.LIGHT, lw=0.6)
    c.text(0.03, 0.22, "mark: median over configurations\nline: down to the lowest", transform=c.transAxes,
           ha="left", va="bottom", fontsize=6.5)
    c.text(0.97, 0.03, "(c)", transform=c.transAxes, ha="right", va="bottom")
    S.save(fig, FIG / "fig_summary.pdf")


if __name__ == "__main__":
    arg = _s.argv[1] if len(_s.argv) > 1 else ""
    if arg == "retrieval":
        retrieval()
    elif arg == "summary":
        summary()
    else:
        obs_bars()
        lookups()
        retrieval()
        summary()
