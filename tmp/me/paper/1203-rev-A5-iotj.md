# Review A5: IEEE Internet of Things Journal (simulated, first round)

Manuscript: "Re-Triggering the Archive Before Retrieval: Query-Time Recursive Triggers over the Flash Log of Telemetry-Poor Geophysical Nodes" (`paper/journal/main_iotj.tex`, 299 lines, commit 6ca3b49 11:37 12/3; PDF 11:37). Line numbers are .tex lines.

Files opened and checked: `results/X116b_obs_confirm.md`, `results/X116b_run.log`, `results/X116_obs_confirm.md`, `results/smoke/SM16_obs_eq.md`, `results/smoke/SM16_obs_eq_run1_reader_bug.md`, `results/X114_link_share.md`, `results/X115_sbd_operating_point.md`, `results/X113_cross_theta.md`, `results/X112_two_users.md`, `results/X112b_whale_filewise.md`, `results/smoke/SM15_harp_eq.md`, `results/smoke/SM13c_avo.md`, `results/X75_confirmatory.md`, `results/X77_pooled_independent.md`, `results/X111_cut_dependence.md`, `results/X111b_network_truth.md`, `results/X109_finite_window.md`, `results/X103_clock_gating.md`, `hw/asic/reports/par4{,cg}/final_report.txt`. Rules: `SPEC/experiments.md` X113, X114, X115, SM16, X116, X116b; `SPEC/CHANGELOG.md` entries 11:05-11:36. Timing: `git log` on `SPEC/experiments.md results/` and the mtimes of the downloaded miniSEED in `host/realdata/obs7d{,_x116,_x116b}/`. I formed the view below before reading A3 and A4.

---

## 1. Claim summary

Telemetry-poor geophysical nodes (floats, ocean-bottom instruments, polar stations) should re-run recursive triggers over their flash archive with a configuration θ chosen at query time and send only an event list. Because the recursive state for an unchosen θ cannot be stored, the paper makes the start of each page's recursion the design variable: a page-local start suffices when events do not dominate their page (earthquakes at seismometers, now with a registered three-week test on autonomous ocean-bottom seismometers), short loud calls need a warm-up of L\* pages, and a warm-up whose start is a fixed function of the page number makes every page's answer independent of the query cut (S5). A read-path datapath implements both starts bit-exactly on an FPGA with a flash emulator and is placed and routed in sky130.

## 2. Decision probabilities (first-round IoT-J)

| Outcome | Probability |
|---|---|
| Reject (incl. reject and resubmit) | 0.30 |
| Major revision | 0.57 |
| Minor revision | 0.11 |
| Accept | 0.02 |

Since A4: a registered C1 earthquake test exists (X116b, ocean-bottom seismometers at recall 0.95 with 0.04 % of raw), S2 is evaluated (X114, X116b candidates/day), most labels are corrected, two figures and a data statement are added. This moves the paper from "coin-flip with reject" to "major revision, likely".

**Single biggest reason:** the paper still never measures what re-triggering the archive gains over the trigger fixed before deployment, on C1 data. Every accuracy comparison holds θ fixed and compares start policies against the streaming trigger with the same θ (S1). The motivating number (a float transmitted 10 of 213 earthquakes, l.34, l.45) is about the deployed trigger missing events, but no experiment shows a re-query with a new θ recovering events that a pre-deployment θ missed in the same C1 archive. X113 is the only cross-θ test; it uses two users in disjoint bands on a hydrophone, and its registered overall verdict is "not supported". Combined with the A3/A4 point that reads do not bind in C1 (so the start choice reduces to "always use the fixed-start warm-up", l.248), a reviewer will see a well-executed study of a secondary design question while the primary IoT claim is untested. The X116b data make this test cheap (see M1).

---

## 3. Major concerns (ranked)

### M1. The gain of query-time re-triggering over the deployed trigger is not measured on C1 data
- **Evidence.** All C1 tests (X116b, X112, SM13c, X43) compare R2w / GLs with D2p under one θ. X113 compares a 50 Hz [3, 20] Hz θ with a 500 Hz [20, 100] Hz θ for a whale user, which is a band mismatch nobody would deploy for that user, and the earthquake half (Q2) failed (1.20, not ≥ 2; `results/X113_cross_theta.md`).
- **Fix (experiment, about half a day, existing X116b data).** Register before computing: on the four 2012-13 OBS stations, a "deployed" θ_0 chosen on the 2014-15 SM16 stations (or a Trnkoczy-default STA/LTA) at the operating point that fits the SBD share (≤ 9 candidates/day), against a re-query θ chosen on the other stations of the X116b set (held-out), also at ≤ 9 candidates/day. Prediction: recall of the re-query exceeds θ_0's by a stated margin. Report the number of truth earthquakes found by the re-query and missed by θ_0 (the analogue of 10 of 213).
- **Effect.** A supported result: reject -0.10, minor +0.05. Even a null result, honestly reported, removes the "untested premise" objection (reject -0.05).

### M2. The registered OBS result is reported as a geometric mean that hides one dominating station and is weaker than the abstract suggests
- **Evidence (`results/X116b_obs_confirm.md`).** Per-station R2w/D2p bytes at recall 0.95: 0.818, 1.072, 1.024, 0.351 (FS05B: 77,389 vs 220,728 bytes). The geometric mean 0.749 is set by FS05B; three of four stations lie at 0.82-1.07. Proposition P predicts page-local cost ≥ the streaming cost (start scale inflated by 1/(1-ρ_E)); a 25 % advantage is therefore selection noise of the held-out operating point, not a property of the method. It also shows that this estimator's noise is of order ±0.25 at n = 4, so the S1 tolerance δ = 0.05 (l.84) cannot be judged from it, and the registered E2 margin (≤ 1.10) is itself twice δ. One station (FS20B) has 3 truth events. The streaming trigger recalls only 0.638 at ten times the true-event bytes, so the "within 0.03 of its recall" (abstract) is at a low-recall operating point.
- **Fix (text, one hour).** In the abstract and l.219 write "page-local needed 0.35-1.07 times the streaming bytes per station (geometric mean 0.75; ≤ 1.10 predicted)" and drop the implication that page-local is cheaper. Add a bootstrap over events (or over station-days) for the ratio and the recall difference. Report the X116 (unjudged) week's values (1.034, -0.026), which agree in direction, so the reader sees all OBS evidence; pooling the 28 days as a sensitivity analysis (exploratory) would add weight.
- **Fix (text).** State that E2's margin 1.10 is looser than δ = 0.05 and why (or judge the result also against 1.05: met).
- **Effect.** Avoids a credibility hit (reject -0.03). Left as is, a careful referee will compute the per-station ratios and question the abstract.

### M3. Fairness of the OBS evidence chain: mostly fair, three disclosures missing
I checked the sequence against git and file mtimes:
- SM16 rule committed 10:52:31; SM16 miniSEED downloaded 10:53:22-10:54:27; first run NO-GO (2 of 4 stations read, fill 0.000/0.001 at G10D, G02D); reader fix committed 11:01:08 with rule, stations and window unchanged; rerun GO (11:05:58). The fix repairs an objective decoding failure (int32 encoding, rate factor/multiplier), not a tuning; the paper discloses it (l.219). **Fair.**
- X116 rule in commit 1d8fc72 (11:05:58); X116 data downloaded from 11:07:21; result "not judged (not feasible)" (18 truth, 2 stations with ≥ 3) committed 11:17:00. **Fair**, and reported as "not feasible" (l.219).
- X116b rule in the same commit 11:17:00 (after X116's numbers were seen); X116b data downloaded from 11:17:26; result 11:36:42; manuscript 11:37:20. The rule is literally X116's (same stations, E1-E4 unchanged), on 21 unseen days chosen mechanically (the days following X116). Labelling it "registered" is defensible.
- **Missing disclosures.** (a) The extension was decided after the X116 values were computed and seen, all in the predicted direction (1.034, -0.026, 1.002; `results/X116_obs_confirm.md`). Say so and give the values. (b) The E1/E2 thresholds were set after SM16 (0.10 %, 0.979), so E1 (≤ 1 %, ten times the smoke value) was an easy prediction; the paper should not present E1 as a risky test. (c) The SPEC header times (SM16 "10:55", X116 "11:10", X116b "11:20") are later than the commits and, for X116 and X116b, later than the start of the downloads (11:07:21, 11:17:26). The commit order is correct, but a reader auditing the registry will see a rule apparently written after the data arrived. Correct the header times to commit times (as was done for X103-X115 in 053d590).
- **Effect.** Small (reject -0.02) but the paper's credibility rests on its registration discipline.

### M4. Technical depth of the propositions (A3 B1-B3, A4 M3) is unchanged
- Proposition P (l.104-107) is still a heuristic with "about", "small", "large", no proof, and is CFAR masking (cited, l.66). The X75 pre-registered predictors of loss size (density, label length/page, slope) all failed (`results/X75_confirmatory.md`: |ρ| ≤ 0.50, p ≥ 0.39) and are not mentioned.
- Proposition A (l.111-114): "shrinks by at most (1-1/T_s)^{WP}" has the direction reversed (the error is multiplied by at most that factor, i.e. shrinks by at least it), and the bound ignores the coupling of the s-recursion to the b-error through |y - b|.
- Proposition C is correct (I rechecked L+s-1 < ms from s ≥ L/(m-1), the read bound q+L+s, and the corrected W(j) ∈ [min(j,L), L+s-1]), but it is an epoch-aligned window; "the two ends of our slot schedule" (l.66) overstates the relation to Glacier and tail-canceling IIR.
- **Fix (text).** Rename P and A as design rules/observations, fix A's wording, report the failed X75 predictors under P. **Fix (experiment, half a day).** Compute ρ_E per page on X116b (picks give event windows) and on HARP whale labels and test the predicted monotone relation; this is now possible on registered C1 data.
- **Effect.** ±0.05 between major and reject; novelty objections will remain with some referees regardless.

### M5. S2 and the operating point: the abstract and Section VI.B frame S2 more favourably than the files
- X116b: 12, 15, 1, 40 candidates/day; only one of four stations meets the SBD share (9/day), which the rule records as "no (report only)". l.219 says "within a factor of a few of a short-burst-data share"; l.214 says "the same point needed only 1-40". Write "fits the dial-up share (registered, supported); exceeds the SBD share on three of four stations".
- X115 (registered follow-up, l.214): the rule computed B1 supported and **B2 not supported** (R2w held-out recall 0.00 vs D2p 0.44 on ILW; `results/X115_sbd_operating_point.md`). The authors' post-hoc reading (only ILW could be held out, at 45-99 candidates/day) is reasonable, but the manuscript reports only in-sample values in which page-local looks better (0.24 vs 0.21) and never states the registered verdicts. Report "registered verdicts: B1 supported, B2 not supported; we read the test as not informative because ..." The rule had no feasibility condition, so the reclassification is post hoc and must be labelled so.
- **Effect.** Small (reject -0.02), but these are exactly the passages a registry-minded referee will check.

### M6. Presentation and residual A4 items
- Data availability (l.262) omits the Cascadia Initiative OBS data (FDSN network 7D), which is now the main registered C1 evidence; the Cascadia Initiative has no citation.
- No data figure (recall-bytes curve, per-station OBS plot); Figs. 1-2 are diagrams only.
- Table I (l.151) still says the finite window has "short memory: more bytes at equal recall", contradicted on C1 data (l.237: 0.85-1.02x).
- 74 J daily budget unsourced for C1 (l.88, l.242); Q.16 undefined (l.99); header comment l.3-4 still says SM15/X112 are running; PDN short at the macro / "not signoff" (X103 G1) not disclosed at l.161.
- Abstract l.34: "below the streaming trigger ... in six of six new files (exploratory), except on files where neither detected the calls" is self-contradictory (six of six vs an exception). Remove the clause.
- **Effect.** About reject -0.03 together.

---

## 4. Numeric and labeling errors (manuscript vs file)

| # | Location | Manuscript | File (path: value) | Verdict |
|---|---|---|---|---|
| 1 | Abstract l.34; l.219; Table II l.180 | page-local "0.75 times its bytes" | `results/X116b_obs_confirm.md`: per-station 0.818, 1.072, 1.024, 0.351; geo. 0.749, arithmetic 0.816 | **Number correct, presentation misleading** (one station sets it; see M2) |
| 2 | l.219; l.194 | OBS operating point "within a factor of a few of a short-burst-data share" | same file: 12, 15, 1, 40/day; rule: "within the SBD share: no (report only)" | **Overstated** (1 of 4 within) |
| 3 | l.214 | X115 "registered follow-up" with in-sample values only | `results/X115_sbd_operating_point.md`: B1 supported (0.444), **B2 not supported** (R2w -0.444); reading "not informative" added after result | **Registered verdict omitted; post-hoc reclassification unlabelled** |
| 4 | l.262 | Data availability lists SCEDC, AVO, DCLDE, ComCat, BirdVox | X116b/SM16 use Cascadia Initiative 7D via EarthScope FDSN | **Omission** (main registered C1 data missing; no citation) |
| 5 | l.214 | Iliamna "66-1,185 candidates a day" stated "for every data set and start" | `results/X114_link_share.md`: R2w 251, 66, **1,262** | **Range incomplete** (66-1,262) |
| 6 | Abstract l.34 | "six of six new files ..., except on files where neither detected the calls" | `results/X112b_whale_filewise.md`: R2w - D2p < 0 in 6 of 6 | **Self-contradictory wording** |
| 7 | l.227 | "page-local below ... ($-0.006$ to $-0.135$, larger where the calls were detectable)" | X112b: largest loss -0.135 at D2p 0.215 (excluded); the only included file (D2p 0.541) -0.067 | **Still overstated** (A4 #5) |
| 8 | Table II l.183; l.222 | "HARP, 8 new files, 39 events" | `results/X112_two_users.md`: ratio from 4 files with ≥ 3 truth (3+5+11+16 = 35) | **Imprecise** (A4 #10, open) |
| 9 | l.227 | X112 whale "two of the three new units had no configuration ..., and the third too few calls per time half, and the one unit that met" | X112: 4 units; CINMS-B_18n, DCPP-A_02n budget; DCPP-C_01n calls per half; DCPP-A_01n included | **Confusing count** (reads as three units) |
| 10 | Table II l.201 | "schedule vs deep: recall +0.006, triggers +2.1 %" without verdict | `results/X111b_network_truth.md`: E3 **not supported** (max count 2.50 %) | **Verdict missing in table** (text l.232 gives the failed 2 %) |
| 11 | l.101 | sketch "pays off ... only when more than about 0.2 one-page queries ... per written page" | `results/X64b_write_vs_read.md` (A4 #7): 0.192 only for ASIC write path, typical NAND; firmware 15.7 | **Condition omitted** (A4 #7, open) |
| 12 | l.161 | "1.58 mm² of placed cells and 4 KB buffer macro"; "no routing violations" | `hw/asic/reports/par4/final_report.txt`: design area 1,575,295 µm² incl. macro; X103: std-cell 853,186 µm²; G1 "PDN short at the macro ... not signoff" | **Ambiguous; disclosure missing** (A4 #11, open) |
| 13 | l.88 vs l.242 | "a full scan of a day at 100 Hz costs 0.2-1.2 %"; datapath "post-layout estimate without clock gating, assuming its clock is stopped while waiting" | l.242 itself: flash reads add 0.17-0.53 %; X103: idle gating not implemented | **Inconsistent / self-contradictory** (A4 #12, open) |
| 14 | l.113 | Prop. A "shrinks by at most $(1-1/T_s)^{WP}$" | algebra: error multiplied by ≤ that factor | **Direction reversed** |
| 15 | `SPEC/experiments.md` l.1139, 1153, 1167 | headers "10:55", "11:10", "11:20" | git: rules in 82928c3 10:52:31, 1d8fc72 11:05:58, 33aed89 11:17:00; downloads from 10:53:22, 11:07:21, 11:17:26 | **Registry timestamps wrong** (order by git is correct) |
| 16 | `results/X116b_obs_confirm.md` | (rule: replace a station if fill < 0.95) | file reports no fill values for the 21 days (X116 header reported fill 1.0) | **Compliance not documented** |
| 17 | `results/smoke/SM15_harp_eq.md` vs l.222 | "0.934 times (geometric mean)" | file column "(a) ratio to D2p" = 1.033 (arithmetic mean of 1.660, 0.954, 0.383, 1.173, 0.996); geometric 0.934 is correct but not in the file; same for SM13c 0.976/0.877 vs file 0.979/0.933 | **Traceability only** (value correct; the file shows a different, less favourable mean; give per-file range 0.38-1.66 in the text) |

Checked and correct: X116b 45 truth, 4 stations, 0.002-0.12 % (median 0.039 %), E2 0.749, E3 -0.024, E4 0.999, 1-40/day, ≤ 0.32 KB/day, "overall supported"; X116 18 truth, 2 stations with ≥ 3, not feasible; SM16 83 truth after fix, two stations in the first run; X114 HARP 1,500-17,000 and 26,000-109,000/day, 0.5-870 KB/day, P1 supported, P2 not judged; X115 36/day and in-sample 0.21-0.33; X113 0.060/0.141, 1.20, overall not supported (now in Table II); X112 0.984/1.000/0.006/-0.127/-0.030; X112b 6 of 6, ≥ -0.001; X75 -0.198/-0.112, -0.019 (0.018 from rounded values)/-0.007; X77 -0.054 (-0.087 to -0.020), 16/20; X111 0.19 %, 77 %, ρ 0.95, 25 %/36-41 %, 59-75 %, 5.6 %, 33-34 %, 13 %, 4.6-6.2 % (5.2); X111b 0.62-1.66 % (0.91), +0.003 to +0.010, 1.2-2.5 % (2.1); X109 1.67x, 4.42x, 0.99x, C1 0.85-1.02; X103 78.3/66.0 mW, 0.84, 3,690 gates, 9.0-10.4 µJ; cost arithmetic l.242 (12,656/1,688/42,188/4,219 pages, 0.17-0.53 %, 1.2 %, 0.2 %, 19 reads, 0.59/0.22/1.4 mJ, 1.1-2.4 %, 4.7-5.9 %); L\* = 1, 3, 12; Fig. 2 example (c(9) = 4).

**Count: 17 items. In the manuscript: 14 (#1-#14): 9 wrong, overstated or omitted statements/verdicts (#2-#7, #9, #10, #14), 3 imprecise or incomplete conditions (#8, #11, #13), 1 misleading presentation of a correct number (#1), 1 ambiguity with a missing disclosure (#12); 5 of these are carried over from A4 (#7, #8, #11, #12, #13). Outside the manuscript: 3 registry/traceability items (#15-#17).**

---

## 5. Status of the A4 major points

| A4 point | Status | Note |
|---|---|---|
| M1: S1 within S2 never shown on C1 data | **Mostly resolved** | X114 gives the link-share table (dial-up yes, SBD no); X116b shows S1 on registered C1 OBS data at 0.04 % of raw, 1-40 candidates/day. Not done: MERMAID float data and a comparison with the deployed trigger (now M1 of this review) |
| M2: S5's necessity contradicted by X111b | **Mostly resolved** | S5 reframed as combine/cache/audit (l.51); abstract and conclusion say "without a change in network recall". l.252 still says the combination "needs query-independent answers"; no concrete harm of non-determinism shown |
| M3: technical depth (P not a proposition, A trivial, C epoch window, W(j) for j < L) | **Partly** | W(j) fixed (l.119). P and A unchanged; X75 failed predictors still unmentioned; "two ends" framing kept; A's wording now noted as reversed (#14) |
| M4: labels and selective reporting | **Mostly resolved** | Ridgecrest exploratory; abstract "six of six new files (exploratory)"; X113 overall verdict in table; STA/LTA 13 % reported; Iliamna telemetry disclosed. New instances: X115 B2 verdict omitted (#3), X111b E3 verdict not in table (#10) |
| M5: call evidence outside C1; C1 seismometer evidence at wrong operating point | **Partly** | C1 seismometer evidence now at R\* = 0.95 (X116b), "bytes within 3 %" dropped. Calls still mostly bioacoustic (acknowledged in Limitations); Table I finite-window cell not fixed; Ridgecrest STA/LTA CI excluding 0 not stated |
| M6: presentation gaps | **Partly** | Figs. 1-2 (diagrams) and data statement added; L\* = 12 on three slots (s = 6, 19 reads) fixed. Open: no data figure, 7D missing from data statement, 74 J unsourced, Q.16, stale header comment, PDN short |
| A4 errors #1-#14 | 8 fixed (#1, #2, #3, #4 with a new counting ambiguity, #6, #8, #9, #13); 5 open (#5, #7, #10, #11, #12); #14 rounding only | see table above (#7, #8, #11, #12, #13 here) |

Summary: the two structural A4 points about evidence (M1 C1 service, M4 labels) are largely fixed, and the OBS chain is reported fairly apart from the three disclosures in M3. What now decides the outcome is the untested premise (re-query gain over the deployed trigger, M1), the honest presentation of the four-station OBS ratio (M2), and the depth objection (M4), which text alone cannot remove.
