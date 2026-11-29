"""X21: pre-registered analyses that the letter did not report (SPEC/experiments.md X21). Existing result files only.

    python host/exp2/x21.py      # -> results/X21_reanalysis.md
"""

import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"
SIGS = ["ECG", "NSTDB-ECG", "Noise+inj", "EEG+inj", "Seismic+inj", "Audio+inj", "Vib+inj"]
NONECG = SIGS[2:]
NAMES = {"D1": "fixed", "D2": "running mean", "D3": "STA/LTA", "D4": "centred MAD", "D5": "CA-CFAR", "D6": "OS-CFAR",
         "P": "PACT", "A1": "page MAD", "A2": "sliding PACT", "R2": "page-reset running mean", "R3": "page-reset STA/LTA",
         "R4": "page-reset MAD", "R5": "page-reset CA-CFAR", "R6": "page-reset OS-CFAR",
         "C1": "PACT, one candidate", "R2w": "page-reset running mean, page-stat init"}
NBOOT, MARGIN = 2000, 0.02


def geo(v):
    v = np.asarray(v, float)
    return float(np.exp(np.log(v).mean())) if len(v) and np.all(v > 0) else np.nan


def bytes_r95(variant):
    sfx = "" if variant == "main" else f"_{variant}"
    lg = pd.read_csv(RES / f"X2_logo{sfx}_R95.csv", dtype={"group": str})
    lo = pd.read_csv(RES / f"X2_loso{sfx}_R95.csv", dtype={"group": str}) if (RES / f"X2_loso{sfx}_R95.csv").exists() else None
    out = []
    for det in [d for d in NAMES if d in set(lg.det)]:
        r = lg[(lg.det == det) & (lg["mode"] == "R")]
        per_sig, miss = [], 0
        for s in SIGS:
            f = r[(r.signal == s) & r.feasible.astype(bool)]
            miss += int((~r[r.signal == s].feasible.astype(bool)).sum())
            per_sig.append(f.pct.mean() if len(f) else np.nan)
        sh = np.nan
        if lo is not None:
            q = lo[(lo.det == det) & (lo["mode"] == "R")]
            if len(q) == len(SIGS) and q.feasible.astype(bool).all():
                sh = geo(q.pct)
        out.append((det, geo([v for v in per_sig if np.isfinite(v)]), sum(np.isfinite(per_sig)), miss, sh))
    return out


def group_diffs(variant, det, base="P", mode="rho2"):
    sfx = "" if variant == "main" else f"_{variant}"
    lg = pd.read_csv(RES / f"X2_logo{sfx}_R95.csv", dtype={"group": str})
    lg = lg[(lg["mode"] == mode) & lg.feasible.astype(bool)]
    a = lg[lg.det == det].set_index(["signal", "group"]).recall
    b = lg[lg.det == base].set_index(["signal", "group"]).recall
    j = pd.concat([a.rename("x"), b.rename("p")], axis=1, join="inner").reset_index()
    j["d"] = j.x - j.p
    return j


def equal_weight(j, sigs=SIGS, seed=0):
    """Mean over signals of the per-signal mean group difference; cluster bootstrap over groups within each signal."""
    rng = np.random.default_rng(seed)
    per = {s: j[j.signal == s].d.to_numpy() for s in sigs if (j.signal == s).any()}
    est = np.mean([v.mean() for v in per.values()])
    boots = np.array([np.mean([rng.choice(v, len(v)).mean() for v in per.values()]) for _ in range(NBOOT)])
    lo95, hi95 = np.percentile(boots, [2.5, 97.5])
    lo90, hi90 = np.percentile(boots, [5, 95])
    return est, (lo95, hi95), (lo90, hi90), len(per)


def shared_table(variant):
    sfx = "" if variant == "main" else f"_{variant}"
    lo = pd.read_csv(RES / f"X2_loso{sfx}_R95.csv")
    return lo[(lo["mode"] == "rho2") & lo.feasible.astype(bool)]


def main():
    L = ["# X21: pre-registered analyses not reported in the letter (2026-11-29)", "",
         "Source files: X2_logo_*_R95.csv / X2_loso_*_R95.csv (held-out, written by x2_report.py), X6b_consistency.csv.",
         "Differences are baseline - PACT. Page-scoped events (paged) unless the variant says otherwise.", ""]

    # 1. primary metric
    L += ["## 1. bytes at recall >= 0.95 (pre-registered primary metric), geometric mean over signals, % of raw", "",
          "| detector | per-signal knob (signals feasible) | folds missing R | shared knob (all 7 feasible) |", "|---|---|---|---|"]
    for det, g, nf, miss, sh in bytes_r95("paged"):
        L.append(f"| {NAMES[det]} | {g:.2f} ({nf}/7) | {miss} | {sh:.2f} |" if np.isfinite(sh) else
                 f"| {NAMES[det]} | {g:.2f} ({nf}/7) | {miss} | infeasible |")

    # 2. equal-weight difference with cluster bootstrap and TOST (per-signal knob, rho <= 2)
    L += ["", "## 2. Signal-equal-weight recall difference (per-signal knob, rho <= 2), cluster bootstrap over groups", "",
          f"{NBOOT} resamples, groups resampled within signal (post hoc analysis choice; no equivalence margin is used).", "",
          "| detector | 7 signals: diff [95 % CI] | 5 non-ECG: diff [95 % CI] | Wilcoxon over groups (pooled) p, nonzero pairs |",
          "|---|---|---|---|"]
    for det in ["D2", "D3", "D4", "D5", "D6", "A1", "A2"]:
        j = group_diffs("paged", det)
        if j.empty:
            continue
        e, c95, c90, _ = equal_weight(j)
        e5, c95b, _, _ = equal_weight(j, NONECG)
        nz = int((j.d != 0).sum())
        p = wilcoxon(j.d, zero_method="wilcox").pvalue if nz > 5 else np.nan
        L.append(f"| {NAMES[det]} | {e:+.3f} [{c95[0]:+.3f}, {c95[1]:+.3f}] | "
                 f"{e5:+.3f} [{c95b[0]:+.3f}, {c95b[1]:+.3f}] | {p:.2g}, {nz}/{len(j)} |")

    # 3. sensitivity runs (v2.1 event rule)
    L += ["", "## 3. Sensitivity runs (pre-registered; v2.1 event rule): running mean - PACT", "",
          "| run | per-signal knob: equal-weight diff [95 % CI] | non-ECG groups: Wilcoxon p | shared knob mean recall: running mean / PACT |",
          "|---|---|---|---|"]
    for v in ["main", "snr3", "snr4", "snr6", "snr8", "rep1", "rep2", "L32"]:
        try:
            j = group_diffs(v, "D2")
        except FileNotFoundError:
            continue
        sigs = [s for s in SIGS if (j.signal == s).any()]
        e, c95, _, _ = equal_weight(j, sigs)
        jn = j[j.signal.isin(NONECG)]
        p = wilcoxon(jn.d).pvalue if (jn.d != 0).sum() > 5 else np.nan
        sh = shared_table(v)
        rm = sh[sh.det == "D2"].set_index("signal").recall.reindex(sigs)
        pc = sh[sh.det == "P"].set_index("signal").recall.reindex(sigs)
        L.append(f"| {v} ({len(sigs)} signals) | {e:+.3f} [{c95[0]:+.3f}, {c95[1]:+.3f}] | {p:.2g} | {rm.mean():.3f} / {pc.mean():.3f} |")

    # 4. realized held-out rho
    L += ["", "## 4. Realized held-out rho (selection constraint rho <= 2)", "",
          "| detector | per-signal knob: mean rho, max signal | shared knob: max signal |", "|---|---|---|"]
    lg = pd.read_csv(RES / "X2_logo_paged_R95.csv", dtype={"group": str})
    lg = lg[(lg["mode"] == "rho2") & lg.feasible.astype(bool)]
    sh = shared_table("paged")
    for det in ["P", "D2", "D3", "D4", "D5", "D6", "A1"]:
        r = lg[lg.det == det].groupby("signal").rho.mean()
        q = sh[sh.det == det].set_index("signal").rho
        L.append(f"| {NAMES[det]} | {r.mean():.2f}, {r.max():.2f} ({r.idxmax()}) | {q.max():.2f} ({q.idxmax()}) |")

    # 5. non-ECG means
    L += ["", "## 5. Mean held-out recall at rho <= 2: 7 signals vs 5 non-ECG signals", "",
          "| detector | per-signal knob 7 / 5 | shared knob 7 / 5 |", "|---|---|---|"]
    for det in ["P", "D2", "D3", "D4", "D5", "D6", "A1"]:
        r = lg[lg.det == det].groupby("signal").recall.mean()
        q = sh[sh.det == det].set_index("signal").recall
        L.append(f"| {NAMES[det]} | {r.reindex(SIGS).mean():.3f} / {r.reindex(NONECG).mean():.3f} | "
                 f"{q.reindex(SIGS).mean():.3f} / {q.reindex(NONECG).mean():.3f} |")

    # 6. page agreement aggregation
    d = pd.read_csv(RES / "X6b_consistency.csv", dtype={"group": str})
    d = d[d.fir_hist == 1]
    L += ["", "## 6. Pages that differ from the whole-log answer (%), pooled vs trial -> group -> signal mean", "",
          "| detector | warm-up pages | pooled | group mean |", "|---|---|---|---|"]
    for det in sorted(d.det.unique()):
        for w in sorted(d[d.det == det].w.unique()):
            x = d[(d.det == det) & (d.w == w)].copy()
            pooled = 100 * (x.pages.sum() - x.agree.sum()) / x.pages.sum()
            x["m"] = 100 * (x.pages - x.agree) / x.pages
            gm = x.groupby(["signal", "group"]).m.mean().groupby("signal").mean().mean()
            L.append(f"| {NAMES.get(det, det)} | {w} | {pooled:.1f} | {gm:.1f} |")

    # 7. X18 page-reset baselines (same protocol)
    if (RES / "X2_logo_pagereset_R95.csv").exists():
        L += ["", "## 7. X18 page-reset baselines vs PACT (same run, page-scoped events)", "",
              "| detector | bytes@R95 geo. mean, per-signal (shared) | per-signal knob rho <= 2: equal-weight diff [95 % CI] | shared knob rho <= 2: mean recall 7 / 5 non-ECG |",
              "|---|---|---|---|"]
        shp = shared_table("pagereset")
        for det, g, nf, miss, shb in bytes_r95("pagereset"):
            sh_ = shp[shp.det == det].set_index("signal").recall
            sh_txt = f"{sh_.reindex(SIGS).mean():.3f} / {sh_.reindex(NONECG).mean():.3f}" if len(sh_) == len(SIGS) else "infeasible on some signals"
            if det == "P":
                L.append(f"| {NAMES[det]} | {g:.2f} ({shb:.2f}) | reference | {sh_txt} |")
                continue
            j = group_diffs("pagereset", det)
            e, c95, _, _ = equal_weight(j, [s_ for s_ in SIGS if (j.signal == s_).any()])
            L.append(f"| {NAMES[det]} | {g:.2f} ({shb:.2f}) | {e:+.3f} [{c95[0]:+.3f}, {c95[1]:+.3f}] | {sh_txt} |")

    # 8. X23 (single-candidate ablation, two-pass page reset) vs PACT, same protocol
    if (RES / "X2_logo_x23_R95.csv").exists():
        L += ["", "## 8. X23: one-candidate PACT and two-pass page-reset running mean vs PACT (same run)", "",
              "| detector | bytes@R95 geo. mean, per-signal (shared) | per-signal knob rho <= 2: equal-weight diff [95 % CI]; 5 non-ECG | shared knob rho <= 2: mean recall 7 / 5 non-ECG |",
              "|---|---|---|---|"]
        shp = shared_table("x23")
        for det, g, nf, miss, shb in bytes_r95("x23"):
            sh_ = shp[shp.det == det].set_index("signal").recall
            sh_txt = f"{sh_.reindex(SIGS).mean():.3f} / {sh_.reindex(NONECG).mean():.3f}"
            if det == "P":
                L.append(f"| {NAMES[det]} | {g:.2f} ({shb:.2f}) | reference | {sh_txt} |")
                continue
            j = group_diffs("x23", det)
            e, c95, _, _ = equal_weight(j)
            e5, c5, _, _ = equal_weight(j, NONECG)
            L.append(f"| {NAMES[det]} | {g:.2f} ({shb:.2f}) | {e:+.3f} [{c95[0]:+.3f}, {c95[1]:+.3f}]; {e5:+.3f} [{c5[0]:+.3f}, {c5[1]:+.3f}] | {sh_txt} |")

    # 9. paired cost of page-locality (stateful - page-local), design signals and natural seismic events
    def lg_(v):
        q = pd.read_csv(RES / f"X2_logo_{v}_R95.csv", dtype={"group": str})
        return q[(q["mode"] == "rho2") & q.feasible.astype(bool)]
    def pair_(va, da, vb, db):
        A = lg_(va); B = lg_(vb)
        A = A[A.det == da].set_index(["signal", "group"]).recall
        B = B[B.det == db].set_index(["signal", "group"]).recall
        j = pd.concat([A.rename("x"), B.rename("p")], axis=1, join="inner").reset_index()
        j["d"] = j.x - j.p
        return j
    L += ["", "## 9. Paired cost of page-locality: stateful - page-local (knob per signal, rho <= 2)", "",
          "Signal-equal-weight mean of per-group differences; 95 % cluster bootstrap (groups within signal). Signals where the "
          "page-local version is infeasible are left out (listed).", "",
          "| pair | diff [95 % CI] | signals | left out |", "|---|---|---|---|"]
    for lab, args in [("running mean - page-restarted (whole-page statistics)", ("paged", "D2", "x23", "R2w")),
                      ("running mean - page-reset (first samples)", ("paged", "D2", "pagereset", "R2")),
                      ("STA/LTA - page-reset", ("paged", "D3", "pagereset", "R3")),
                      ("centred MAD - page-reset", ("paged", "D4", "pagereset", "R4")),
                      ("CA-CFAR - page-reset", ("paged", "D5", "pagereset", "R5")),
                      ("OS-CFAR - page-reset", ("paged", "D6", "pagereset", "R6")),
                      ("sliding PACT - PACT", ("paged", "A2", "paged", "P"))]:
        j = pair_(*args)
        sigs = [s_ for s_ in SIGS if (j.signal == s_).any()]
        e, c95, _, _ = equal_weight(j, sigs)
        L.append(f"| {lab} | {e:+.3f} [{c95[0]:+.3f}, {c95[1]:+.3f}] | {len(sigs)} | {', '.join(s_ for s_ in SIGS if s_ not in sigs) or '-'} |")
    if (RES / "X26c_heldout.csv").exists():
        ho = pd.read_csv(RES / "X26c_heldout.csv")
        sig = "Ridgecrest 1-9 Hz"
        L += ["", f"## 10. Paired cost of page-locality on natural seismic events ({sig}, per station, leave one station out)", "",
              "| pair | budget | mean diff | per station | bootstrap over stations 95 % |", "|---|---|---|---|---|"]
        rng = np.random.default_rng(0)
        for lab, a_, b_ in [("running mean - page-restarted", "D2", "R2w"), ("STA/LTA - page-reset", "D3", "R3"),
                            ("STA/LTA - page-restarted", "D3", "R3w")]:
            for B in (2.0, 3.0):
                A = ho[(ho.signal == sig) & (ho.det == a_) & (ho.budget == B)].set_index("group").recall
                Bq = ho[(ho.signal == sig) & (ho.det == b_) & (ho.budget == B)].set_index("group").recall
                d = (A - Bq).dropna()
                if d.empty:
                    continue
                bs = [d.sample(len(d), replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(NBOOT)]
                L.append(f"| {lab} | rho <= {B:g} | {d.mean():+.3f} | {' / '.join(f'{v:+.2f}' for v in d)} | "
                         f"[{np.percentile(bs, 2.5):+.3f}, {np.percentile(bs, 97.5):+.3f}] |")

    # 11. multi-seed replication (X27): shared knob and per-signal knob means over the 5 non-ECG signals
    L += ["", "## 11. Injection seeds (X27): mean held-out recall at rho <= 2 over the 5 non-ECG signals", "",
          "| detector | seed 0 shared / per-signal | seed 1 shared / per-signal | seed 2 shared / per-signal |", "|---|---|---|---|"]
    srcs = {0: {"P": "paged", "D2": "paged", "R2": "pagereset", "R2w": "x23", "C1": "x23"}, 1: "x27rep1", 2: "x27rep2"}
    for det in ["P", "D2", "R2", "R2w", "C1"]:
        cells = []
        for seed in (0, 1, 2):
            v = srcs[seed][det] if seed == 0 else srcs[seed]
            try:
                sh = shared_table(v)
                lg2 = pd.read_csv(RES / f"X2_logo_{v}_R95.csv", dtype={"group": str})
            except FileNotFoundError:
                cells.append("-")
                continue
            lg2 = lg2[(lg2["mode"] == "rho2") & lg2.feasible.astype(bool) & (lg2.det == det)]
            a1 = sh[sh.det == det].set_index("signal").recall.reindex(NONECG).mean()
            a2 = lg2.groupby("signal").recall.mean().reindex(NONECG).mean()
            cells.append(f"{a1:.3f} / {a2:.3f}")
        L.append(f"| {NAMES[det]} | " + " | ".join(cells) + " |")

    # 12. the pre-registered test: group-level Wilcoxon on log byte ratio at the per-signal R95 operating point, Holm
    lgR = pd.read_csv(RES / "X2_logo_paged_R95.csv", dtype={"group": str})
    lgR = lgR[(lgR["mode"] == "R") & lgR.feasible.astype(bool)]
    Pp = lgR[lgR.det == "P"].set_index(["signal", "group"]).pct
    tests = []
    for det in ["D1", "D2", "D3", "D4", "D5", "D6"]:
        X = lgR[lgR.det == det].set_index(["signal", "group"]).pct
        j = pd.concat([X.rename("x"), Pp.rename("p")], axis=1, join="inner").dropna()
        lr = np.log(j.x / j.p)
        pv = wilcoxon(lr).pvalue if (lr != 0).sum() > 5 else np.nan
        tests.append([det, len(j), float(np.median(lr)), float(np.exp(lr.mean())), pv])
    order = sorted([t for t in tests if np.isfinite(t[4])], key=lambda t: t[4])
    holm = {t[0]: min(1.0, t[4] * (len(order) - i)) for i, t in enumerate(order)}
    L += ["", "## 12. Pre-registered test: group-level Wilcoxon on log(bytes baseline / bytes PACT) at recall >= 0.95, per-signal knob, Holm", "",
          "| detector | groups | median log ratio | geometric mean ratio | p | p (Holm) |", "|---|---|---|---|---|---|"]
    for det, n, md, gm, pv in tests:
        L.append(f"| {NAMES[det]} | {n} | {md:+.3f} | {gm:.3f} | {pv:.2g} | {holm.get(det, float('nan')):.2g} |")

    # 13. signal-level intervals (signals as the unit)
    L += ["", "## 13. Signal-level intervals: mean over signals of the per-signal difference, bootstrap over the 7 signals", "",
          "| pair | diff | 95 % bootstrap (signals as unit) | 95 % t interval (6 df) | Wilcoxon p (signals) |", "|---|---|---|---|---|"]
    rng = np.random.default_rng(3)
    for lab, args in [("running mean - PACT", ("paged", "D2", "paged", "P")),
                      ("running mean - page-restarted running mean", ("paged", "D2", "x23", "R2w")),
                      ("sliding PACT - PACT", ("paged", "A2", "paged", "P"))]:
        j = pair_(*args)
        per = j.groupby("signal").d.mean()
        bs = [per.sample(len(per), replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(NBOOT)]
        from scipy import stats as _st
        hw_ = _st.t.ppf(0.975, len(per) - 1) * per.std(ddof=1) / np.sqrt(len(per))
        pw = wilcoxon(per.values).pvalue if (per != 0).sum() > 1 else np.nan
        L.append(f"| {lab} | {per.mean():+.3f} | [{np.percentile(bs, 2.5):+.3f}, {np.percentile(bs, 97.5):+.3f}] | "
                 f"[{per.mean() - hw_:+.3f}, {per.mean() + hw_:+.3f}] | {pw:.2g} |")

    # 14. cost across byte budgets (X22, held-out curves)
    if (RES / "X22_pareto.csv").exists():
        pq = pd.read_csv(RES / "X22_pareto.csv")
        L += ["", "## 14. Held-out recall difference across budgets (X22; knob per signal)", "",
              "| budget rho <= B | running mean - page-restarted | running mean - PACT |", "|---|---|---|"]
        for B in sorted(pq.budget.unique()):
            q = pq[pq.budget == B].set_index("det").recall
            if {"D2", "R2w", "P"} <= set(q.index):
                L.append(f"| {B:g} | {q['D2'] - q['R2w']:+.3f} | {q['D2'] - q['P']:+.3f} |")

    # 15. recall differences at matched realized bytes (X22 held-out curves; reviewer G-meth W4)
    if (RES / "X22_pareto.csv").exists():
        pq = pd.read_csv(RES / "X22_pareto.csv")
        L += ["", "## 15. Held-out recall difference at matched realized bytes (other detector's curve interpolated at the "
              "running mean's realized bytes; mean of seven signals)", "",
              "| budget rho <= B | running mean bytes % | vs page-restarted: reported / matched | vs PACT: reported / matched |",
              "|---|---|---|---|"]
        for B in sorted(pq.budget.unique()):
            a_ = pq[(pq.det == "D2") & (pq.budget == B)]
            if a_.empty:
                continue
            pa, ra = float(a_.pct.iloc[0]), float(a_.recall.iloc[0])
            cells = []
            for oth in ("R2w", "P"):
                b_ = pq[(pq.det == oth) & (pq.budget == B)]
                o = pq[pq.det == oth].sort_values("pct")
                ri = float(np.interp(pa, o.pct.values, o.recall.values))
                cells.append(f"{ra - float(b_.recall.iloc[0]):+.3f} / {ra - ri:+.3f}" if not b_.empty else "-")
            L.append(f"| {B:g} | {pa:.1f} | " + " | ".join(cells) + " |")

    # 16. bytes at recall 0.95, page-restarted / stateful running mean, per signal (X28 run: both in one run)
    import re as _re
    from scipy import stats as _st2
    rep = (RES / "X2_report_x28.md").read_text()
    def _tab(head):
        seg = rep[rep.index(head):].split("\n## ")[0]
        rows = [l for l in seg.splitlines() if l.startswith("|")]
        hdr = [c.strip() for c in rows[0].strip("|").split("|")]
        return hdr[1:8], {r.strip("|").split("|")[0].strip(): [float(c.split()[0]) for c in r.strip("|").split("|")[1:8]] for r in rows[2:]}
    L += ["", "## 16. Bytes % of raw at recall >= 0.95: page-restarted (R2w) over stateful (D2) running mean, per signal (X28 run)", "",
          "| knob | " + " | ".join(_tab("## Per-signal knob (LOGO): bytes %")[0]) + " | geometric mean | 95 % t interval (signals) | without Noise+inj |",
          "|---|" + "---|" * 10]
    for lab, head in (("per signal", "## Per-signal knob (LOGO): bytes %"), ("shared", "## Shared knob (leave-one-signal-out): held-out bytes %")):
        sig, t = _tab(head)
        a_ = np.array(t[[k for k in t if k.startswith("running mean")][0]])
        b_ = np.array(t[[k for k in t if k.startswith("page-reset running mean, page-stat init") or k.startswith("page-restarted running mean") and "HW" not in k][0]])
        lr = np.log(b_ / a_)
        hwi = _st2.t.ppf(0.975, len(lr) - 1) * lr.std(ddof=1) / np.sqrt(len(lr))
        L.append(f"| {lab} | " + " | ".join(f"{v:.2f}" for v in b_ / a_) + f" | {np.exp(lr.mean()):.3f} | "
                 f"[{np.exp(lr.mean() - hwi):.2f}, {np.exp(lr.mean() + hwi):.2f}] | {np.exp(np.delete(lr, sig.index('Noise+inj')).mean()):.3f} |")
    # 17. paired cost on the seismic data at the X29a gain (64 counts), per station
    if (RES / "X26x29_heldout.csv").exists():
        hx = pd.read_csv(RES / "X26x29_heldout.csv")
        L += ["", "## 17. Paired cost of page-locality on the seismic data at a gain for ~64 counts (X29a): stateful - page-local, per station", "",
              "| pair | budget | mean diff | per station (CLC / JRC2 / TEH / SRT / MPM / WAS2) |", "|---|---|---|---|"]
        for lab, a1, b1 in (("running mean - page-restarted", "D2", "R2w"), ("STA/LTA - page-reset", "D3", "R3"),
                            ("STA/LTA - page-restarted", "D3", "R3w")):
            for B in (2.0, 3.0, 4.0):
                qa = hx[(hx.det == a1) & (hx.budget == B)].set_index("group").recall
                qb = hx[(hx.det == b1) & (hx.budget == B)].set_index("group").recall
                j = pd.concat([qa.rename("a"), qb.rename("b")], axis=1, join="inner")
                if len(j) < 6:
                    continue
                dd = (j.a - j.b).reindex(["CLC", "JRC2", "TEH", "SRT", "MPM", "WAS2"])
                L.append(f"| {lab} | rho <= {B:g} | {dd.mean():+.3f} | " + " / ".join(f"{v:+.2f}" for v in dd) + " |")

    (RES / "X21_reanalysis.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
