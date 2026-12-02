# Audit: registered rule (SPEC/experiments.md) vs code (host/exp2) vs printed verdict (2026-12-02)

Scope: X98, X99, X99b, X100, X81, X66, X56, X55, X62, X91, X97. I also looked quickly at X100b, X100c and X98c, because the manuscript uses them.
Method: I read each rule section and its script line by line. I also read the shared functions each script calls: `core.events / events_paged / match / nbytes`, `dets.d2_running / d2_running_pageinit / d2_running_pagestart / per_page / lookback / sketch_starts / prevpage_starts / _start_run`, `x52.front_end / segment / group_pooled / tint`, `x55.held_out / budget`, `r1.envelope_at / interp_held_out`, `r1b.held_out / kappa / signflip`, `x60.call_extents / starts / run_start`, and `sm7.random_mask`.
Nothing in the repo was run or changed. The only checks were read-only: awk over `results/X99_curves.csv.gz` and the NBM label files.

Shared items that every test uses and that match their rules:
- front-end: 16-tap `firwin(16,[2000,9000])`, quantized with `stress.quantize` (x52.py:46-47)
- match tolerance: ±1,200 samples (x52.py:34)
- merge distance: 1,200 samples
- knob grid: k = 1.00 to 6.00 in steps of 0.25 (dets.py:907)
- page-scoped events: `events_paged`
- recall, rho and bytes pooled over each unit's trials (x52.py:143-153)
- t interval (x52.py:134-140)
- exact two-sided sign-flip test, 64 sign patterns

---

## X98 (x98.py)

| rule item | code | match? |
|---|---|---|
| 6 units × 300 segments; excludes X52, X55, X62, X81; `default_rng(9800+u)`, no replacement | x98.py:43-58 (exclusion chain 52→55→62→81, then seed 9800+u) | yes |
| pipeline as in X55/X62; scored from page 16 | A0 = 16P (x98.py:28); x62 front-end, TOL, DMERGE | yes |
| D2p = stateful, page-scoped events, run from segment start | `("D2p", D.d2_running, …)` with `events_paged` (x98.py:40, 81) | yes |
| R2w, Sa, G1, G2, Sk; D2 report only | `D.grid_x62()` (dets.py:722-730) | yes |
| structures (Tb, Ts) = 3×3 | S (x98.py:31), grid_x62 S | yes |
| metric: exactly 10x; structure picked on the other units by mean interpolated upper envelope; held-out unit's envelope value (`r1.interp_held_out`, R = 10) | x98.py:121; r1.py:211-229 | yes |
| per-unit difference, mean, 95 % t, exact sign-flip p | x98.py:110-113, 134-135 | yes |
| Q1: upper bound < 0 → loss confirmed | x98.py:142 | yes |
| Q2 Sa − G2: ±0.05 → equal; lower > 0 → sketch better; upper < 0 → lookback better; otherwise inconclusive | x98.py:143-144 | yes |
| Q3 G2 − D2p: ±0.05 → equivalent; otherwise not shown | x98.py:145 | yes |
| printed verdicts | Q1 −0.191 (−0.248, −0.135) → loss; Q2 −0.045 (−0.078, −0.012) → lookback better; Q3 (−0.006, +0.057) → not shown | all follow the rule |

## X99 (x99.py)

| rule item | code | match? |
|---|---|---|
| 150 starting segments i per unit, with i and i+1 both unused by X52/55/62/81/98; `default_rng(9900+u)` | x99.py:45-66 | yes |
| 128 pages; pages 0-95 warm-up; only pages 96-127 scored | NPG2 = 128, A0 = 96P (x99.py:30-32); truth ≥ A0 | yes |
| grid Tb ∈ {32,128} × Ts ∈ {512,2048,8192,32768,65536} | x99.py:35 | yes |
| REF = stateful from trial start | `D.d2_running(y)` on the whole trial, `z[A0:]` (x99.py:130-131) | yes |
| R2w: start from own-page statistics | `scored_pages(L=0)` (x99.py:106-110) | yes |
| B2/B4: aligned block statistics (later pages of the block included), start at block start, run to page j | x99.py:101-105 | yes |
| G1/G2/G4/G8: start at page j−L statistics, run on | x99.py:106-110 | yes |
| FX: **z = y / σ_u**; σ_u = median over the unit's trials of mean \|y\| over the first 8 pages; no structure | σ_u: x99.py:81-84 (matches). z: `zf = y[A0:] / (tr["sig_u"] * C + EPS)` (x99.py:137) | **no**: extra factor C = sqrt(pi/2) ≈ 1.253 (see D1) |
| every detector uses page-scoped events | `events_paged` (x99.py:124) | yes |
| metric (a): structure from the other units; operating point at exactly 10x on the unit's own envelope | `interp_held_out` (x99.py:183) | yes |
| metric (b): transferred threshold `x55.held_out(…, budget)` | x99.py:185-187 | yes |
| T1, T3, T4 thresholds | x99.py:215-219 | yes |
| report: chosen Ts distribution (share ≥ 32,768); G1-G8 vs REF | x99.py:208-211, 224 | yes |
| printed verdicts | T1 loss; T3 −0.054 (−0.101, −0.006) → lookback better; T4 (−0.386, −0.099) → adaptive needed | follow the rule |

Checked, not a deviation: two drawn i can be adjacent (trial i+1 = segment i+1 plus segment i+2). Their scored pages never overlap, because trial i scores segment i+1 pages 32-63 and trial i+1 scores segment i+2 pages 32-63. Only warm-up audio is shared.

## X99b (x99b.py)

| rule item | code | match? |
|---|---|---|
| no new run; drop every Ts = 65,536 structure from X99 curves | x99b.py:11-13 | yes |
| recompute (a), (b), T1/T3/T4, L sweep and chosen structures; FX unchanged | re-runs `x99.main()` on the filtered file (x99b.py:15-19) | yes |
| printed verdicts | T1 loss; T3 (−0.086, +0.002) → inconclusive; T4 adaptive needed | follow the rule |

Cosmetic: the X99b body text still says "Ts 512 ... 65,536". Only the title was replaced (x99b.py:20).

## X100 (x100.py)

| rule item | code | match? |
|---|---|---|
| 300 wav files of 1-40 MB from `train_nbm_orig`, picked with `default_rng(10000)` | **not in repo.** The fetch/selection script is missing; x100.py just globs the directory (x100.py:82-84). All 300 wavs on disk are 1-40 MB | **unverifiable** (D4) |
| ffmpeg to 24 kHz mono; drop files < 64 pages; first min(128, pages) pages | x100.py:90-96 | yes |
| truth: Latin binomial regex; next `\` line's frequency range overlaps 2.5-8.5 kHz | x100.py:53-79. Labels with no frequency line would be kept (line 77, `lo is None`), but 0 of 3,590 species labels lack one (awk check), so this has no effect | yes |
| D2p, R2w, Sa, G1, G2, Sk, P2; Tb ∈ {32,128,512} × Ts ∈ {512,2048,8192} | x100.py:112-114 | yes |
| P2 = start from page j−2 statistics | `own[:2] + own[:-2]` (x100.py:42-46) | yes |
| 6 groups from a random permutation of file numbers | x100.py:85-86. The rule gives no seed; the code uses rng(10000) | yes |
| metric (a) / (b) | `interp` / `transferred` (x100.py:142-166) reimplement r1/x55 exactly | yes |
| feasibility: D2p (a) ≥ 0.3 | x100.py:205 | yes |
| N1, N2, N3, N4 thresholds | x100.py:211-219 | yes |
| printed verdicts | N1 loss replicated; N2 equivalent; N3 as good as lookback (−0.031, +0.004); N4 not shown | follow the rule |

## X81 (x81.py)

| rule item | code | match? |
|---|---|---|
| 300 new segments per unit, `rng(8100+u)`, excludes X52/X55/X62 | x81.py:37-52 | yes |
| θ_ref per unit from R1 D2p curves (X62), other 5 units pooled, rho ≤ 10, max recall, ties broken by fewer bytes | x81.py:70-82 | yes |
| inclusion: ≥ 30 D2p-found calls, list written before the starts are computed | `ref()` writes X81_units.txt; `run()` reads it (x81.py:203-221) | yes |
| PL, PREV, NEXT, L1, L2 starts; same θ_ref; page-scoped events, merge 1,200 | x81.py:141-167, 118 | yes |
| SUR: b = b*_j + (m_j′ − b*_j′) s*_j / s*_j′, s = s*_j s0_j′ / s*_j′, with j′ a **different** page from a random permutation | formula matches (x81.py:144-147). j′ = `perm[jj]` with `perm = rng.permutation(pages)` (x81.py:134), and nothing excludes j′ = j | **minor no** (D2) |
| scored pages 16-62; detection = any event of that start within ±1,200 | x81.py:32, 114-125 | yes |
| H-A: R = pooled M_SUR / M_PL; unit bootstrap 10,000; p = P(R ≥ 0.5); supported if upper < 0.5 and Holm ≤ 0.05; F1 if lower ≥ 0.5 | x81.py:240-255, 271-272 | yes |
| H-B: d = M_next − (M_PL + M_prev)/2; one-sided t; 95 % t bounds | x81.py:256-259, 273-274 | yes |
| H-E: Q pooled; bootstrap; p = P(Q ≤ 2); not judged below 20 calls; F4 if upper < 1.2 | x81.py:245-250, 260-263, 275-277 | yes |
| Holm over the three p values | x81.py:265-270 | yes |
| secondary (report only): budget-10x recall with each start's own knob; L2 − D2p equivalence | **not computed** in `report()` | **no, report-only** (D3) |
| printed verdicts | H-A supported (upper 0.408 < 0.5); H-B supported (upper −0.142); H-E inconclusive (1.30-2.12) | follow the rule |

## X66 (x66.py)

| rule item | code | match? |
|---|---|---|
| X62's 1,800 segments; scored from page 16; R2w from X62 curves, D2p from R1 run; M and Mr run fresh | x66.py:62-86 | yes |
| M and Mr as defined in X60/SM7 (call extent ±75 ms search, 5 ms RMS, max/10 vs 1.413×floor, ±10 ms margin, < 256 samples → add previous page) | x60.py:45-95, sm7.py:32-51 | yes |
| seed `default_rng(6600 + trial index)` | `enumerate(trs, start=k)` over units in order (x66.py:42, 68) | yes |
| primary R1b (κ interpolated, structure at κ, held-out value at κ) | r1b.py:24-61 | yes (matches R1b definition) |
| K1: lower > 0 and sign-flip p ≤ 0.05 → supported; upper < 0 → opposite | x66.py:101-102 | yes |
| K2: Mr − R2w within ±0.05 → no effect | x66.py:103 | yes |
| printed verdicts | K1 supported (+0.108 to +0.147, p = 0.031); K2 "no effect" (+0.004 to +0.047) | follow the rule (see note N2) |

## X56 (x56.py)

| rule item | code | match? |
|---|---|---|
| X55's 360 segments | `x55.unit_trials` (x56.py:76) | yes |
| P ∈ {1024, 2048, 4096, 8192} in the software model; D2 independent of P | x56.py:26, 63-71. `per_page`, `lookback` and `d2_running_pagestart` read the global `D.P` at call time (dets.py:191-201, 311-323, 364-372) | yes |
| D2p, R2w, RB, G1, G2 (L pages = L×P); events paged at P | x56.py:36-41, 49 | yes |
| scored from sample 32,768 for every P | A0 (x56.py:27) | yes |
| metric: budget-10x held-out recall, difference to D2 | x56.py:92-107 | yes |
| M1: monotone over the four P values and (8192 − 1024) lower > 0 → supported; upper < 0 → contradicted | x56.py:109-112 | yes |
| printed verdict | monotone; +0.213 (+0.052, +0.374) → supported | follows the rule |

## X55 (x55.py)

| rule item | code | match? |
|---|---|---|
| 60 segments per unit excluding X52; `rng(5500+u)` | x55.py:277-286 | yes |
| D2, D2p, R2w, G1, G2, RB, RBh; 9 structures; scored from page 16 (plus page 0) | x55.py:261-274; WS = (0, 16) | yes |
| primary: rho ≤ 10 held-out recall, difference to D2; secondary: bytes at recall 0.5 (targets 0.40-0.60) | x55.py:267-268, 341-390 | yes |
| feasibility ≥ 0.3; C2'', C1', C3', control thresholds | x55.py:421-430 | yes |
| printed verdicts | feasible; cost confirmed; C1' not shown (upper 0.109); C3' does not remove; control "differs" (upper 0.061 > 0.03) | follow the rule |

## X62 (x62.py)

| rule item | code | match? |
|---|---|---|
| 300 segments per unit excluding X52 and X55; `rng(6200+u)` | x62.py:38-49 | yes |
| Sa: previous page's raw mean and 16-lag autocovariance; m = Σh·mean/2^15, s0 = sqrt(2/π)·sqrt(h′Ch)/2^15; page 0 starts from its own statistics | dets.py:686-702 | yes |
| Sk, D2, R2w, G1, G2; 9 structures | dets.py:722-730 | yes |
| A: budget-10x held-out recall vs D2; B: bytes at recall 0.95 vs stateful over all Ts | x62.py:101-150 (SE33 = all three Ts, x36.py:27) | yes |
| E1, E2, E3 thresholds | x62.py:159-166 | yes |
| printed verdicts | E1 replicated (upper −0.001); E2 inconclusive (±0.097); E3 not shown | follow the rule |

## X91 (x91_chance.py)

| rule item | code | match? |
|---|---|---|
| X55 curves at W = 16; truth recomputed; stop if any n_truth differs | x91_chance.py:24-65 | yes |
| X55 held-out choice; per-trial event count M placed uniformly in [0, n_s); `core.match`; 1,000 repetitions; `rng(9100)` | x91_chance.py:67-88 | yes |
| A1, A2: lower > 0 → above chance; A3: lower > 0 / upper < 0 / otherwise | x91_chance.py:107-117 | yes |
| printed verdicts | A1, A2 above chance; A3 "not explained by event counts" (+0.138 to +0.287) | follow the rule |

## X97 (x97.py)

| rule item | code | match? |
|---|---|---|
| R2c: R2w at the same structure and knob k; drop the z > k samples ±128; fall back if fewer than P/4 samples remain; same recursion and event rule | x97.py:34-56, 76-87 | yes |
| R2c3: censor at 3 | x97.py:83-85 | yes |
| X55's 360 segments; page 16; budget-10x held-out; difference to D2; D2, R2w, G2 recomputed | x97.py:71-107. Means 0.407 / 0.220 / 0.453 equal X55's | yes |
| C-1 thresholds; report R2c − R2w, R2c3, G2 − D2 | x97.py:122-128 and table | yes |
| printed verdict | does not remove (upper −0.093) | follows the rule |

## Re-analyses also used by the manuscript (quick check)

| test | rule item | code | match? |
|---|---|---|---|
| X100b | Tb = 32, each Ts, own envelope at 10x; starts: page-local, sketch, j−1, j−2, L = 1, 2 (4, 8 for X99b); contraction (1 − 1/Ts)^(LP) | x100b.py:15-53 (adds B4 for X99b, harmless) | yes |
| X100c | every (Tb, Ts); judgment (3) "number of cells where L = 2 beats the reference" | the table covers every cell; the judgment lines count only Ts ≥ 2,048 (x100c.py:118). The Ts = 512 G2 cells are all 0.000, so the count is unchanged | minor, no effect (D5) |
| X98c | (a) and (b) at R = 3, 5, 10, 20, "each start" | R2w, Sa, G1, G2 only; Sk and P2 left out (x98c.py:150-151) | minor, report-only (D5) |

---

## Verified deviations, ranked by how much they could change a verdict

1. **D1. X99/X99b FX scale (T4).** Rule: "FX (고정 threshold: z = y / σ_u, σ_u = unit의 trial 첫 8 page 평균 |y|의 중앙값; 구조 없음)". Code, x99.py:137: `zf = y[A0:] / (tr["sig_u"] * C + EPS)`, which adds the factor C = sqrt(π/2) ≈ 1.253. As a result the knob grid 1-6 covers 1.25σ_u to 7.5σ_u instead of 1σ_u to 6σ_u.
   *Verdict risk: low.* Read-only check of X99 curves: FX rho at the highest knob (k = 6) is 23.0 / 24.6 / 13.7 / 29.3 / 15.6 / 4.8 for units 01/02/03/05/07/10. So in 5 of 6 units FX never reaches rho ≤ 10, even with the higher thresholds the factor gives. The rule-literal scale would reach the budget even less often, so T4 "adaptive needed" cannot flip because of this factor.
   Related caveat, not a code deviation: because of this range problem, FX's metric (a) value in 5/6 units is a straight line from (0, 0) to its first grid point (`r1.envelope_at`), and metric (b) is undefined (printed `nan`). T4 rests on the knob grid not reaching FX's operating point. The manuscript should say this.
2. **D2. X81 surrogate can draw j′ = j (H-A).** Rule: "같은 unit · 같은 구간의 다른 page j′ (무작위 순열)". Code, x81.py:134, 144: `perm = np.random.default_rng(seed).permutation(list(pages))` … `jp = perm[jj]`, with no exclusion of fixed points. On average about 1 of the 47 pages per trial (~2 %) gets exactly the page-local start.
   *Verdict risk: very low, and conservative.* It pushes SUR toward PL, i.e. R toward 1. The observed R is 0.302 with upper bound 0.408 < 0.5, so fixing it can only make H-A stronger.
3. **D3. X81 secondary outputs missing.** Rule: "2차 (보고만): 예산 10배 recall (각 시작이 자기 knob을 고름), L = 2 − D2p 동등 (±0.05)". `report()` (x81.py:233-289) does not compute them. No verdict depends on them. Fix this only if the manuscript cites them.
4. **D4. X100 file selection cannot be checked.** Rule: "크기 1–40 MB인 파일에서 `numpy.random.default_rng(10000)`으로 300개". No selection or fetch script is in the repo (x100.py only globs the directory). What can be checked: 300 wav + 300 txt on disk, all between 1 and 40 MB. Whether the draw used rng(10000) cannot be checked from the repo. Suggest committing the selection script or file list.
5. **D5. Report-only coverage gaps.** X100c judgment (3) counts only Ts ≥ 2,048 cells (x100c.py:118); the Ts = 512 G2 cells are 0.000, so there is no effect. X98c leaves out the Sk and P2 starts (x98c.py:150-151).

No deviation of the X82 kind was found: data selection, scoring window, reference, structure grid, knob grid, metric, test and thresholds all match in the 11 confirmatory tests. Every printed verdict follows the rule's thresholds.

## Notes, not deviations (interpretation risk)

- N1. ±0.05 equivalence checks use strict `lo > -0.05 and hi < 0.05` in X97, X98, X99 and X100, and `>=` / `<=` in X55, X62 and X66. No interval lies on a boundary, so no verdict changes.
- N2. X66 K2 prints "random masking has no effect (margin 0.05)", as the rule says. But the interval +0.004 to +0.047 excludes 0. "No effect" should be worded "within 0.05 (small positive effect)".
- N3. X97: R2c equals R2w in every unit by construction (censoring at k changes only pages already above k). The result file notes this. The verdict follows the rule, but it is close to trivial; R2c3 (+0.05 recovery) is the informative row.
- N4. SM7/X66 random mask: a call extent that crosses a page boundary is moved within the page where the mask starts (sm7.py:43-45). The rule ("같은 page") does not cover this case.
- N5. X100: labels with no frequency line would count as truth (x100.py:77), but none exist in the 300 files.
