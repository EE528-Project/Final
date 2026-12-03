# Review A4: IEEE Internet of Things Journal (simulated, first round)

Manuscript: "Re-Triggering the Archive Before Retrieval: Query-Time Recursive Triggers over the Flash Log of Telemetry-Poor Geophysical Nodes" (`paper/journal/main_iotj.tex`, 270 lines; compiled PDF 6 pages, 09:58 12/3). Line numbers below are lines of the .tex file.

Files opened and checked: `results/X113_cross_theta.md`, `results/X112_two_users.md`, `results/X112b_whale_filewise.md`, `results/X111_cut_dependence.md`, `results/X111b_network_truth.md`, `results/X109_finite_window.md`, `results/X103_clock_gating.md`, `results/X43_seismic_lookback.md`, `results/X26c_report.md` (pick count), `results/X75_confirmatory.md`, `results/X77_pooled_independent.md`, `results/X98_matched_bytes.md`, `results/X62_sketch_start.md`, `results/X64b_write_vs_read.md`, `results/smoke/SM13c_avo.md`, `results/smoke/SM15_harp_eq.md`, `hw/asic/reports/par4/final_report.txt`, `hw/asic/reports/par4{,cg}/*_power_all.txt`, file sizes in `host/realdata/dec/pcm/*n/`. Rules: `SPEC/experiments.md` X43 (l.560), SM13/SM13b/SM13c (l.1028-1053), SM15 (l.1054), X112 (l.1070), X112b (l.1085), X111b (l.1092), X113 (l.1103), X75 (l.1164), X103 (l.1497), X109 (l.1525), X111 (l.1536). I formed the view below before reading A3.

---

## 1. Summary of the claim

Telemetry-poor geophysical nodes (floats, sea-floor hydrophones, polar stations) should re-run recursive triggers (running-mean normalizer, recursive STA/LTA) over their flash archive with a configuration chosen at query time and send only an event list. Because the recursive state for a not-yet-chosen configuration cannot be stored, the paper argues that the start of each page's recursion is the design variable: a page-local start is enough when events do not dominate their page (earthquakes at seismometers), short loud calls need a warm-up of L* pages, and a warm-up started at a fixed function of the page number (staggered slots) makes every page's answer independent of how the query is cut (S5), which a continuous warm-up does not. A read-path datapath implements both starts bit-exactly on an FPGA board with a flash emulator and is placed and routed in sky130.

## 2. Decision probabilities (first-round IoT-J)

| Outcome | Probability |
|---|---|
| Reject (incl. reject and resubmit) | 0.40 |
| Major revision | 0.50 |
| Minor revision | 0.09 |
| Accept | 0.01 |

Since A3 the draft has improved: the hardware placeholders are filled (X103), the L* consistency run exists (X111b), there is a cross-configuration test (X113), the write-time sketch is acknowledged, and the X111 L* numbers are corrected. That moves it from "major, leaning reject" to "major, coin-flip with reject".

**Single biggest reason:** the paper never shows the service working in its own reference deployment (C1). S1 is defined at recall 0.95 (l.78) and S2 as a link share (l.79). On every C1 data set the evidence sits either far below R\* at link-relevant budgets, or at R\* with budgets of 5-47 % (earthquakes) or 8-31 % (whale calls) of the raw data. S2 is never evaluated. Meanwhile the paper's own cost analysis says reads do not bind in C1 (l.82, l.217, l.223), so the start choice, which is the paper's technical core, reduces to "always use the fixed-start warm-up". An IoT-J reviewer will ask what the C1 user actually gains, and the manuscript cannot yet answer with a number.

---

## 3. Major concerns (ranked), with fixes and effect on the decision

### M1. The end-to-end service (S1 within S2) is not shown on any C1 data
- **Evidence.**
  - HARP earthquakes: recall at 10x the true-event bytes is 0.006 for every start (X112, all detectors). Recall 0.95 needs 1.88-11.0 MB per file, which is 5-47 % of the 50 Hz raw data (files of 23.5-40.3 MB at 50 Hz; `host/realdata/dec/pcm/*n/*.s16` are 234.85 and 402.6 MB at 500 Hz).
  - HARP whale user under the whale configuration θ_w: recall at 10x is only 0.141 (X113; per-file range 0.015-0.444). Recall 0.95 needs 18.1-126.2 MB per file, i.e. about 8-31 % of the 500 Hz raw data.
  - Iliamna: mean recall at 10x is 0.132 (SM13c).
  - Ridgecrest: recall 0.33-0.47 at 2-3x the true-event bytes, i.e. 10-14 % of raw (X43).
  - None of these is converted into candidates per day, then into the 8-byte list of l.74, then into a share of SBD (360 B/day), dial-up or the 600-baud modem (l.72). S2 (l.79) is therefore asserted, not tested. The byte metric counts a raw window per candidate (l.217), so it is not the link cost of the event list either.
- **Fix (text plus a cheap computation, about half a day).** Add a table: for each C1 data set and start, candidates per day at the chosen operating point, list bytes per day, and the share of each link class. Then state honestly which (data, link) pairs meet S2 at what recall.
- **Fix (experiment, one to two days, uncertain outcome).**
  - Either add a front end that can detect the headline events within budget on hydrophones: a T-phase band envelope with long STA/LTA, still in θ.
  - Or use real MERMAID float data (EarthScope-Oceans publishes MERMAID records with the triggered/reported windows). The paper's opening example is a MERMAID float (l.45); one test on float data with the float's own fixed trigger as the baseline would be the single most persuasive addition for IoT-J.
- **Effect.** The table alone: reject -0.05. Float data showing a gain over the fixed on-board trigger: reject -0.15, minor +0.05.

### M2. S5's operational necessity is contradicted by the paper's own X111b
- **What the paper claims.** Coincidence triggers "need" query-independent answers (l.233, l.227, l.55), and S5 makes answers "combined, cached and audited" (l.51).
- **What X111b shows.** With the continuous warm-up at L\* = 12, network recall against 2,009 catalog events stays within a narrow band across 20 random query plans. For example, for RM(Tb=32) the continuous warm-up gives 0.4689-0.4749 against 0.4719 for deep pages (all seven structures: C min to max within about 0.007 of D). The fixed-start schedule produces 1.2-2.5 % more triggers than deep pages and so failed its own E3 count criterion. So query dependence at L\* changes 0.9 % of the triggers but does not measurably change network accuracy. The manuscript does not report the C recall range (the file has it, column "C recall min-max").
- **The abstract's wording.** The abstract says the continuous warm-up "changed 0.9 % of three-station coincidence triggers with the query plan" (l.34). The metric is the change relative to deep pages, not plan-to-plan variability (A3 C8c, still open).
- **Fix (text).** Re-derive S5 as a determinism/reproducibility requirement: a cached or merged answer must equal a recomputed one, and the host must be able to verify bit-exactly (l.80). Report the X111b C recall range and say that, at L\*, accuracy is not the reason. Remove "which network coincidence triggers need" from the conclusion.
- **Fix (experiment, optional, about one day).** Show a concrete harm of non-determinism: for example, merging answers of overlapping queries yields duplicate or contradictory events, or a host cache keyed by page produces mismatches. Count them on Ridgecrest with the existing x111 harness.
- **Effect.** The text fix avoids a credibility hit (reject -0.05). Without it, a reviewer who reads Table II row l.183 against l.184 will see the tension.

### M3. Technical depth and the role of the propositions in C1
- **Proposition P (l.98-101) is not a proposition.** It uses "about", "small" and "large" and has no proof. It is CFAR masking (cited at l.66). The pre-registered predictors of loss size in X75 (event density, label length per page) all failed (|ρ| ≤ 0.50, p ≥ 0.39), and the manuscript does not mention this.
- **Proposition A (l.105-108)** is a one-line contraction bound. The paper itself shows that reaching ε = 0.05 in state leaves 25-41 % of pages with different event sets (X111 E1b, l.207), so L\* is not an S1 rule.
- **Proposition C (l.116-122)** is correct (I checked the slot-reuse inequality L+s-1 < ms and the read bound q+L+s), but it is the epoch-aligned hopping window. Equation (l.113) states W(j) ∈ [L, L+s-1], which is false for j < L, where W(j) = j. Related work still presents Glacier and tail-canceling IIR as "the two ends of our slot schedule" (l.66).
- **Fix (text).** Call P and A design rules or observations. State W(j) = j for j < L. Report the failed X75 predictors under P.
- **Fix (experiment, about half a day, existing curves and labels).** Compute ρ_E per page from labels (BirdVox, HARP) and Ridgecrest picks, and test whether the page-local loss rises with ρ_E as P predicts. This is the only way P becomes falsifiable.
- **Effect.** Moderate (major vs reject ±0.05). The novelty objection will remain for some reviewers whatever is done. The systems framing (service model, SLOs, design space with sketch / page-local / fixed-start, cost-based choice) is the defensible contribution and should lead.

### M4. Labels and selective reporting (several are new since A3)
- **Ridgecrest is labelled "registered"** (Table II l.167; l.197 "that registered test"). The rule in `SPEC/experiments.md` l.560 marks X43 "탐색용" (exploratory) with "보고 (판정 없음)" (report only, no verdict): fixed before results, but with no prediction or verdict.
- **Abstract l.34: "page-local detection was below the streaming trigger in every file we scored".** X75 scored HAT-A_02 (DCLDE 2018 HARP, blue whale), where page-local 0.065 > reference 0.045, and kerguelen2005 (ABZ blue whale), 0.146 > 0.145. X112b counts files with D2p < 0.3 as "scored", so the same standard includes these units. "By up to 0.20" comes from X75 CINMS-B_18 (0.198), not from the new files (max 0.135).
- **X75 HARP rows (Table II l.173)** are a by-kind subset (sensitivity (c)) of a test whose primary verdict was "not judged". The label "(registered test, overall not judged)" still suggests the row is a registered result.
- **X113 is labelled "(registered)" (l.180, l.192) and the table shows only Q1.** The registered overall verdict is "not supported" (Q2 failed: 1.20, not ≥ 2). The text reports the failure, but the table row does not.
- **X111 E1c.** STA/LTA reaches 13.3 % whole-event differences at L\*, which fails the prediction of < 10 % written in ARGUMENT 30 (recorded in the X111 file). The text reports only the running mean's 5.6 % (l.207).
- **SM13 rule (l.1028 of experiments.md).** It required stating in the manuscript that the AVO stations actually have telemetry ("실제로는 telemetry가 있음을 원고에 밝힌다"). l.197 does not say so, and it does not say that SM13c was NO-GO.
- **Fix (text, about two hours).** Correct each label as above. Change "every file we scored" to "in 6 of 6 new files and in 7 of 9 HARP/ABZ blue-whale units of X75". Add the X113 verdict to the table.
- **Effect.** Reject -0.05 if fixed. If a referee finds these, they compound into a reject, because the paper's selling point is its registration discipline (l.155).

### M5. The call evidence is mostly outside C1, and the C1 seismometer evidence is at the wrong operating point
- **The calls that carry Proposition A come from:**
  - BirdVox, 24 kHz networked units (mains/unspecified power), the X98 -0.191 result.
  - NBM European recordings, the -0.073 result.
  - Pooled bioacoustic units (X77, exploratory).
  - Two HARP units from a not-judged test.
  - Design signals that include ECG and EEG (X109; the STA/LTA -0.12 at l.223).
  None of these is the C1 node.
- **The only C1 seismometer accuracy evidence (Ridgecrest) is at recall 0.33-0.47**, not at R\* = 0.95 where S1 is defined (l.78). The page-local STA/LTA loss there has a CI that excludes zero (-0.025 to -0.001 at 2x; -0.041 to -0.017 in the ±64-sample match, X43). The text gives -0.014 but not that it is systematic.
- **Iliamna per-station ratios range from 0.54 to 1.26** (n = 3 stations; ILS has 3 truth picks). The abstract's "bytes within 3 %" (l.34) is a geometric mean of noisy values, so the S1 tolerance δ = 0.05 cannot be judged from it.
- **The finite window (Table I l.139)** is still described as "short memory: more bytes at equal recall". On the C1 data it was 0.85-1.02x (l.212, X112 FW2 0.851). The table contradicts the paper's own Section VI.D.
- **Fix (text).** Lead with what is registered and in-domain. Scope Proposition A's support explicitly as "bioacoustic data on the same instrument class". Drop "bytes within 3 %" from the abstract. Fix the Table I finite-window cell.
- **Fix (experiment).** See M1 (float data or a T-phase front end). One more seismometer data set at an operating point near R\* would also help.

### M6. Presentation gaps that will be flagged at first read
- No figures: no recall-bytes curve, no schedule diagram, no per-unit plot.
- No data/code availability statement.
- The 74 J daily budget (l.82, l.217) is unsourced here. It comes from a 24 kHz BLE recorder model (main_sensj Table I), not from a float or OBS.
- The datapath is shown with m = 3 and L = 2 (l.149). The design rule needs L\* = 12 at T_s = 8,192: s = 6 and q+18 reads with three slots, or m = 13 slots for the s = 1 that Section VI.F assumes (l.217). This is not discussed.
- "Q.16" is undefined.
- The header comment (l.3-4) still says SM15/X112 are running.
- The sky130 result (l.149) omits the PDN short at the macro that X103 G1 records ("not signoff").
- **Fix (text).** All of the above. Add 2-3 figures.
- **Effect.** Small individually; together, about reject -0.03.

---

## 4. Numeric and labeling errors (manuscript vs file)

| # | Location | Manuscript | File (path: value) | Verdict |
|---|---|---|---|---|
| 1 | Table II l.184 | schedule vs deep "triggers +2.3 %" | `results/X111b_network_truth.md`: per-structure 2.26, 2.18, 2.19, 2.50, 2.18, 2.40, 1.23 % → mean 2.13 %, pooled (12,061 / 11,801) 2.20 % | **Wrong** (2.1 or 2.2 %) |
| 2 | Table II l.167; l.197 | Ridgecrest "(registered)", "that registered test" | `SPEC/experiments.md` l.560 X43: "탐색용", "보고 (판정 없음)" | **Label wrong**: exploratory, pre-specified, no verdict |
| 3 | Abstract l.34 | page-local "below the streaming trigger in every file we scored (by up to 0.20)" | `results/X75_confirmatory.md`: HAT-A_02 (HARP Bm) R2w 0.065 vs D2p 0.045; kerguelen2005 0.146 vs 0.145; 0.198 is X75 CINMS-B_18, while the new files (X112b) max out at 0.135 | **Overclaim / merged sources** |
| 4 | l.202 | X112 not feasible because "calls clustered in time left too few per time half" | `results/X112_two_users.md`: CINMS-B_18n and DCPP-A_02n excluded for "no configuration within budget"; only DCPP-C_01n for "calls per half < 10" | **Inaccurate reason** (2 of 3 exclusions are budget) |
| 5 | l.202 | per-file loss "larger where the calls were detectable" | `results/X112b_whale_filewise.md`: largest loss -0.135 at D2p 0.215 (excluded); the only included file (D2p 0.541) shows -0.067 | **Overstated** (not monotone) |
| 6 | l.217 | "adds at most L+s page reads … (L\*=12, s=1) that is 13 reads instead of one" | Prop. C (l.118): ≤ q+L+s = 14 incl. FIR page; "adds L+s = 13" gives 14 total; s = 1 needs m = 13 slots, but the datapath has m = 3 (l.149) → s = 6, ≤ 19 reads | **Internal inconsistency** |
| 7 | l.95 | sketch "pays off … only when more than about 0.2 one-page queries are made per written page" | `results/X64b_write_vs_read.md`: 0.192 only for typical NAND energy with an ASIC write path at L = 2; MCU firmware 15.7; datasheet max ASIC 0.668 | **Condition omitted** (for a firmware C1 node the break-even is ~16) |
| 8 | Table II l.180; l.192 | X113 "(registered)" showing only Q1 0.060 vs 0.141 | `results/X113_cross_theta.md`: Q2 not supported (1.20) → "**Overall: not supported**" | **Incomplete label** in table |
| 9 | l.207 | "most differences are moved event boundaries … 5.6 % … for the running mean at L\*" | `results/X111_cut_dependence.md` E1c: SL up to 13.29 % at L\*, failing the < 10 % prediction recorded there | **Failed prediction omitted** |
| 10 | Table II l.170; l.197 | "HARP, 8 new files, 39 events" | `results/X112_two_users.md`: ratio from 4 files with ≥ 3 truth (3+5+11+16 = 35 events) | **Imprecise** (unchanged from A3) |
| 11 | l.149 | "1.58 mm² of placed cells and 4 KB buffer macro" | `hw/asic/reports/par4/final_report.txt`: design area 1,575,295 µm² **including** the macro; X103: std-cell 853,186 µm²; X103 G1: PDN short at the macro, "not signoff" | **Ambiguous; disclosure missing** |
| 12 | l.217 vs l.82 | datapath scan 0.2 % "without clock gating, assuming its clock is stopped while waiting"; l.82 "0.2-1.2 %" | X103: ungated par4 10.5-12.2 µJ/page (the source comment l.216 cites 10.2-11.8); idle gating is not implemented (X103 notes); l.82 omits flash reads (0.17-0.53 %, l.217) → total 0.4-1.7 % | **Minor inconsistency**; the phrase is self-contradictory |
| 13 | l.197 | Iliamna rule disclosure | `SPEC/experiments.md` SM13: manuscript must state the AVO stations have telemetry; `results/smoke/SM13c_avo.md`: **NO-GO** | **Required disclosure missing** |
| 14 | l.202; Table II l.173 | X75 warm-up "within 0.019" (CINMS-B_18) | X75 table: 0.393 - 0.375 = 0.018 | Rounding only (negligible) |

Checked and correct:
- X113 0.060 / 0.141 / 1.20.
- SM15 0.934 (geometric mean of 1.660, 0.954, 0.383, 1.173, 0.996), 0.997, +0.009.
- SM13c 0.976 and 0.877 (geometric), per-station 0.54-1.26.
- X112 0.984 / 1.000 / 0.006 / -0.127 / -0.030; "5-47 % of raw" (1.88 MB / 40.26 MB = 4.7 %, 11.04 MB / 23.49 MB = 47 %).
- X112b 6 of 6, -0.006 to -0.135, G2 ≥ -0.001.
- X77 -0.054 (-0.087 to -0.020), 16/20.
- X111: 0.19 %, 77 %, ρ = 0.95, 25 % / 36-41 %, 59-75 %, 5.6 %, 33-34 %, E2 4.6-6.2 % (mean 5.2).
- X111b: 0.62-1.66 % (mean 0.91), +0.003 to +0.010, 1.2-2.5 %, recall +0.006.
- X109: 1.67x, worst 4.42x, G2 0.99; FW on C1 0.85-1.02 (geometric: SM15 0.86, X112 0.851, SM13c 1.02).
- X103: 78.3 → 66.0 mW, 0.84, clock network +35 %, 3,690 gates, 9.0-10.4 µJ.
- X98: sketch -0.020 (-0.058 to +0.019). X62: sketch 1.13x. Ridgecrest 9,891 picks (X26c).
- Cost arithmetic (l.217): 12,656 / 1,688 / 42,188 pages; 0.17-0.53 %, 1.2 %, 0.40 / 0.15 / 0.95 mJ, 1.1-2.4 %, 4.7-5.9 %.

**Count: 14 items (4 wrong or overclaimed numbers or statements: #1, #3, #4, #6; 5 labeling or omitted-verdict errors: #2, #8, #9, #13, plus #5; 4 imprecise/minor: #7, #10, #11, #12; 1 rounding: #14).**

---

## 5. Status of A3's points

| A3 point | Status | Note |
|---|---|---|
| Overall 1 / A4: reads do not bind in C1, so P and the per-query start choice are moot | **Not resolved** | l.223 now says "always warming up is a reasonable default", which concedes the point; no C1 read constraint is shown |
| Overall 2 / C6: hydrophone earthquakes undetectable; MERMAID lead example | **Partly** | l.197 states it plainly ("not detectable within a link budget … only not contradicted"); abstract and intro still lead with the MERMAID earthquake example; no T-phase front end |
| Overall 3 / C2: whale evidence post hoc; X112 -0.030 omitted | **Partly** | -0.030 is now reported (l.174, l.202); the X75 two-unit row is still presented as a "registered test" row |
| Overall 4 / C8a,b: strawman L = 2; schedule distance not reported | **Resolved** | X111b at L\* and schedule vs deep reported (l.207, l.183-184); but see #1 (2.3 % wrong) |
| C8c: "with the query plan" vs deep-page metric; plan-to-plan variability | **Not resolved** | abstract l.34 wording unchanged; no plan-to-plan number |
| A1: 74 J budget not grounded in C1 | **Not resolved** | still unsourced (l.82, l.217) |
| A2: DART a poor example | **Partly** | kept as link context (l.45, l.72); acceptable |
| A3: S5 asserted, not derived; no harm shown | **Partly / now contradicted** | X111b measured network recall; it shows no accuracy harm at L\* (M2), but the text still says triggers "need" S5 |
| A5: sketch omitted; "only design freedom" false | **Resolved** | l.49 and l.95 present the sketch with numbers; break-even condition omitted (#7) |
| A6: S2 never evaluated | **Not resolved** | l.217 explains the byte metric but gives no link-share table (M1) |
| A7: no pre-deployment vs query-time θ baseline | **Partly** | X113 added (cross-user); the overall registered verdict "not supported" is not in the table; no same-user default-vs-tuned comparison |
| B1: P not a proposition; X75 predictors failed | **Not resolved** | text unchanged; failed predictors not mentioned |
| B2: A is trivial; margin argument unvalidated | **Not resolved** | unchanged (l.109) |
| B3: C is an epoch-aligned window; uncited; W(j) = j for j < L | **Partly** | panes / Tangwongsan now cited (l.66); "two ends" framing kept; W(j) for j < L still wrong in eq. l.113 |
| B4: S5 vs S1 trade-off hidden | **Partly** | X111b numbers given (l.207); Table I l.138 still says only "as a warm-up of L to L+s-1 pages" |
| C1: blanket "all registered" sentence | **Partly** | sentence now qualified (l.155), but Ridgecrest still labelled registered (#2) |
| C3: X112b weight; +0.135 noise; in abstract | **Partly** | labelled exploratory; +0.135 not mentioned; still drives "every file" in the abstract (#3) |
| C4: Ridgecrest operating point; STA/LTA loss; "windowed" | **Partly** | operating point and -0.014 stated (l.197); CI excluding 0 not stated; "windowed" vs X43 detector not reconciled |
| C5: mixed aggregation; per-unit spread | **Partly** | geometric means used throughout; Iliamna spread given; SM15 spread (0.38-1.66) not given; no CIs |
| C7: finite window in-domain contradicts | **Mostly resolved** | l.212 reports 0.85-1.02; Table I l.139 still says "more bytes at equal recall" |
| C8 E1-at-L\* misquote | **Resolved** | 25 % RM / 36-41 % SL, 59-75 % (l.207, l.225) |
| C9: no figures | **Not resolved** | |
| C10: universal language, small n | **Partly** | "restores the recall (within 0.02)" fixed; "every file" remains |
| D1: placeholders | **Resolved** | X103 numbers filled and match the file; no energy claim |
| D2: L\* = 12 on the datapath | **Not resolved** | see #6 |
| D3: data/code availability | **Not resolved** | |
| Minor: "up to 0.20" merged | **Not resolved** | #3 |
| Minor: 8 files / 39 events | **Not resolved** | #10 |
| Minor: per-read energy inconsistency | **Resolved** | l.217 now 9.7-31 µJ per page consistently |
| Minor: Spearman scope; FIR length symbol; Q.16; title length | **Not resolved** | |
| A3 table: "agreed on 59-64 %" | **Resolved** | now 59-75 % |

Summary of A3 status: 6 resolved or mostly resolved (overall 4, A5, C7, C8 misquote, D1, energy minor), 15 partly, 12 not resolved. The structural points (A4 reads moot, A6 S2, B1-B3 depth, C9 figures) are the ones still open, and they decide the outcome.
