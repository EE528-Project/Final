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

    (RES / "X21_reanalysis.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
