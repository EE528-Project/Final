# Review A7: main_iotj.tex (IEEE IoT-J, regular paper), 2026-12-03

Manuscript: "Query-Independent Answers from Recursive Triggers over the Flash Log of Telemetry-Poor Geophysical Nodes" (10 pages).
Panel: R1 (systems / IoT storage), R2 (seismology / signal processing), R3 (methodology / statistics), AE.
Previous rounds: reject probability A4 0.40, A5 0.30, A6 0.27 (major 0.60).

Numbers spot-checked against results files (all relative to Final/results/):

| # | Manuscript number | Source | Check |
|---|---|---|---|
| 1 | Cascadia warm-up 0.999x, page-local 0.749x, recall -0.024, median 0.039 % (abstract "0.04 %") | X116b_obs_confirm.md | match |
| 2 | Cascadia per-station page-local 0.82, 1.07, 1.02, 0.35, "G10B" | X116b table, sorted order FS01B, FS05B, FS20B, G10B: 52410/64076=0.82, 84474/78788=1.07, 4610/4504=1.02, 77389/220728=0.35 | match (0.35 is G10B) |
| 3 | Alaska page-local 2.76x / "2.8 times", 15.5, 0.97, 1.4, fourth not reached | X120 table, sorted LA32, LA33, LA34, LT13 | ratios match; but 2.76 = cube root of 15.49*0.970*1.400 (three stations only), see E1 |
| 4 | Alaska warm-up 0.80x, median 0.067 %, recall -0.032 | X120 (GLs 0.804; 1.0, 1.0, 1.0, 0.42 per station) | match; 0.80 comes entirely from LT13, see E9 |
| 5 | X119 Spearman 0.32, p=0.20; X119c 0.02; whale shares 0.004-0.05, OBS 0.29-0.61, losses up to 0.135 | X119_rho_e.md, X119c_rho_excess.md | match |
| 6 | Lookups 13/45, 38-42/45, +0.33, 0.69 and -0.27, 1.2-2.6 entries/day, 0.4-1.7 cand./day | X117_targeted_requery.md | match |
| 7 | Replication 0.84/0.87/0.89, 69-72/83, 25/83, <=6.3 entries/day | X117b_targeted_requery.md (GLs 0.839, R2w 0.865, D2p 0.889; event-weighted 0.855/0.831/0.867 x 83 = 71/69/72) | match |
| 8 | Presence J -0.02 (theta_s), 0.05 (theta_w, all starts) | X118_presence.md | match |
| 9 | Pre-chosen week 1.03x, -0.026 | X116_obs_confirm.md (1.034, -0.026) | match |
| 10 | Cost: 19 reads, 0.59 mJ, 0.22 mJ, 1.4 mJ, 4,219 pages, 0.17-0.53 % | arithmetic from 9.7-31 uJ, 11.8 uJ, 72.7 uJ per page | match |

Raw numbers are mostly right. The problems are aggregation (E1, E9), out-of-date text that still describes the Cascadia-only claim (E2-E6), and a theory narrative that the paper's own X119c measurement contradicts (E7).

---

## Reviewer 1 (systems, IoT storage and in-storage processing)

**Summary.** Telemetry-poor geophysical nodes keep a raw flash archive and could answer trigger queries over it. With recursive detectors, a page's answer depends on where the query starts reading. The authors require that a page's answer be the same in every query that covers it (S5). They propose a fixed-start staggered warm-up schedule (Prop. C, q+L+s reads, m state slots), keep page-local detection as an option, and implement both on an FPGA/sky130 datapath that is bit-exact with the host.

**Strengths.**
- The problem statement is clean and stated for the IoT setting, and S5 is a sensible, testable service level.
- Prop. C is correct and simple, the schedule figure is clear, and the reads/state trade-off (Table II) is useful.
- The hardware is bit-exact in 284/284 board runs and the 4,678 alone-vs-in-request pages are equal. The energy claim was honestly withdrawn ("we claim no energy advantage").
- Table I (answer sizes against link shares) makes S2 concrete.

**Major weaknesses.**
1. *Thin systems novelty once page-local is demoted.* With the warm-up now the default, the core contribution is "align warm-up starts to fixed page epochs and replicate the recursion". That is the pane/epoch-alignment idea [panes, tangwongsan] applied to a non-associative recursion with a ring of m slots. The paper concedes the related point in Related Work. A one-paragraph proof and one schedule figure carry the main contribution, and IoT-J readers will ask what is non-obvious here.
2. *The hardware is not needed for the claim.* Section V says "the method is equally a firmware design" and that energy and speed do not bind in C1. The datapath then serves only as a reproducibility demonstration, which a software host/firmware pair would also give. Either motivate the datapath (read-disturb, faster streams, Section VI-I) or shorten it.
3. *No end-to-end system result.* No Iridium or acoustic-modem link is exercised, the board uses a flash emulator, and query frequency is assumed. For IoT-J at least a trace-driven end-to-end simulation of a contact schedule is expected (queries, answers, follow-up raw-window requests, byte budget over weeks).
4. *Discussion contradicts the design rule* (see E4): Section VII still tells seismologists to use page-local starts at seismometers, after Alaska showed 2.8x the bytes.

**Minor.**
- The duplicate `\label{sec:eval:calls}` (lines 291-292) gives a LaTeX multiply-defined-label warning.
- In Section VI-I, the 100 Hz day cost splits flash and compute, but the 1 kHz figures (1.1-2.4 %, 4.7-5.9 %) silently add them. Use one convention.
- Section V gives 9.0-10.4 uJ/page with gating; Section VI-I uses 10.2-11.8 uJ/page without. Say in the text which one is used where.
- "and assumes the catalog reaches the user" (line 326): subject-verb agreement.

**Recommendation:** Major revision.

---

## Reviewer 2 (seismology and detection signal processing)

**Summary.** The paper evaluates page-local, continuous warm-up and fixed-start warm-up starts of a running-mean normalizer and recursive STA/LTA on ocean-bottom seismometers (Cascadia 7D, Alaska XO), land data (Ridgecrest, Iliamna), HARP hydrophones (earthquakes and blue-whale D calls) and bird flight calls. It also tests catalog-targeted lookups within an Iridium SBD share.

**Strengths.**
- Real autonomous OBS data, the C1 node itself, now from two deployments. The Alaska test was registered before download.
- Failed predictions are reported plainly (Alaska E2, X119, X119c, X117 overall, X117b, X118).
- The lookup analysis honestly separates "value of the stored record" from "value of query-time configuration" with the write-time low-threshold log (41/45).

**Major weaknesses.**
1. *The physical story for page-local loss is refuted by the paper's own measurement but still printed.* Section IV (lines 147-148) says the loss is large "for short, loud, rare events" with large rho_E, and "short calls on a quiet hydrophone are the opposite" of earthquakes. Section VI-B (line 285) attributes the Alaska failure to codas filling the 41 s pages, which "raises rho_E". X119c measured the opposite: whale calls have the *smallest* excess shares (0.004-0.05) and the largest losses, and Alaska has *smaller* shares (0.14-0.27) than Cascadia (median 0.38). The Section heading "page-local suffices when they do not dominate the page" rests on the same refuted story. Prop. P may be correct, but it then explains the start-scale inflation and not the loss. Remove the narrative, or restate it as a hypothesis that the data refuted.
2. *Prop. P covers only the scale.* Page-local detection also starts the baseline b at the page mean, which the event shifts. The proof sets "the input both runs share" aside, yet |y_n - b_n| differs between the page-local and reference runs whenever the baselines differ. The comparison point s_B is also not the streaming state, which carries the previous page's events and the decay. So "exactly 1/(1-rho_E)" in the abstract is exact relative to s_B, by the definition of s_B, and not relative to the streaming trigger. The identity is two lines of algebra, and calling it a proposition oversells it.
3. *Alaska aggregation.* The 2.76x geometric mean drops the station where page-local never reached 0.95, while the warm-up's 0.80 averages four stations. On three stations the warm-up equals streaming (1.0, 1.0, 1.0), and the 0.80 comes from one station (LT13, 0.42). The Cascadia paragraph discloses the analogous one-station effect (G10B); the Alaska paragraph does not.
4. *What does "SNR >= 5 visible" select?* On Alaska the visible events are M 3.7-5.5 at 150-190 km, so the truth set is dominated by regional events whose codas span pages. Report the per-station event counts with distance and magnitude, and recall at 0.95 per station. LT13 needs 1.25 % of raw and 413 candidates/day, outside SBD and well above the "1-40/day" claim kept in Table I.

**Minor.**
- Line 58: "a seismic user for whom page-local suffices" refers to the hydrophone, where every start recalls 0.006 for earthquakes. "Suffices" is vacuous there.
- Line 288: "Proposition~P is supported by the seismometer data" is out of date after Alaska.
- Data Availability omits the AACSE (network XO) data and has no citation for the experiment.
- The "second public European flight-call set" should be named.

**Recommendation:** Major revision.

---

## Reviewer 3 (methodology, registration, statistics)

**Summary.** Rules are registered before scoring, and failures and exploratory changes are labeled. Since the last round the authors added a second registered OBS deployment, two registered rho_E tests (both failed), Prop. P and a change of default.

**Strengths.**
- The registration discipline is unusually good for this venue, and the evidence table marks the status of each row.
- Changing the default to the fixed-start warm-up is the correct response to the failed predictions. The authors did not rescue page-local with post-hoc measures.

**Major weaknesses.**
1. *The rho_E test measures a different outcome from the failure it should explain.* Alaska failed on bytes at held-out recall 0.95 (E2), while recall at 10x the true-event bytes passed (-0.032). X119/X119c rank "loss = recall at 10x", and Alaska is not among the 18 units. The failure that motivated X119b is therefore not in the rank test, and the test outcome has floor problems: four of the 18 units (HARP earthquakes) have loss 0.000 because every start recalls 0.006. Ties at zero for a quarter of the units limit the Spearman test's power, which the paper should state.
2. *Sample size behind "warm-up matches streaming".* Each registered claim rests on 3-4 stations and 30-45 events, and the strongest OBS ratios are geometric means dominated by a single station (G10B for page-local at Cascadia, LT13 for the warm-up at Alaska). Report per-station values in the evidence table, or a bootstrap interval over stations.
3. *Out-of-date sentences that still describe the Cascadia-only evidence* (Limitations, Table I, the evidence table header, Discussion; see E2-E6) suggest the revision was patched rather than reconciled. A reader cannot tell which claim the authors stand behind.
4. *Abstract scope.* "Neither rho_E nor three other measures predicted the size of this loss across 18 units": the three proxies were tested on 5-7 call-type units (line 148), not on the 18.

**Minor.**
- The new-file whale result (-0.030, "just outside our registered recovery margin") is reported as "within 0.03" in the abstract and as "kept the streaming trigger's accuracy" in the Conclusion. Say "within 0.03, outside the registered 0.02 margin on one unit".
- The conclusion says the continuous warm-up changed about 1 % of coincidence triggers "without changing their recall". Recall vs deep pages was measured for the fixed-start schedule (+0.003 to +0.010), not for the continuous warm-up.

**Recommendation:** Major revision (leaning reject if the contribution is judged only on the schedule).

---

## Associate Editor

The submission is more honest and better calibrated than A6. The default now follows from the evidence, and both new registered tests are reported as failures. But the revision shifts the weight of the paper:
(a) the positive page-local story has shrunk to "weak earthquakes at one deployment";
(b) the remaining positive contribution, the fixed-start schedule, is simple, and R1 doubts that it is novel enough for IoT-J;
(c) several sections still argue the superseded claim (page-local safe for earthquakes, rho_E explains loss, one OBS deployment, OBS lists at most 0.32 KB/day).
Item (c) is fixable and must be fixed; (a) and (b) decide between major revision and rejection. The authors should (i) reconcile all sections with the new default, (ii) drop or correctly qualify the rho_E physical narrative, (iii) report the Alaska aggregation correctly, and (iv) strengthen the systems contribution: an end-to-end contact/link simulation, and a clear statement of what the schedule adds over epoch-aligned windows.

**Decision probabilities:** accept 0.01, minor 0.09, major 0.62, reject 0.28.

(Against A6, reject is about unchanged, 0.27 -> 0.28. The second deployment and Prop. P are offset by a weaker positive story, the thin novelty once page-local is demoted, and the new internal contradictions. If items E1-E10 are fixed, reject should fall to about 0.22.)

---

## Concrete, verifiable errors

E1. **Alaska 2.76x is a three-station geometric mean.** Lines 221, 285 and the abstract ("needed 2.8 times its bytes off Alaska"): 2.76 = (15.49 x 0.970 x 1.400)^(1/3), so LT13, where page-local never reached 0.95, is excluded. The warm-up's 0.804 includes all four stations. State "2.8x over the three stations where it reached 0.95; not reached on the fourth" and do not set the two numbers side by side as if they were comparable.

E2. **Limitations is out of date.** Line 326: "The registered C1 earthquake evidence is one ocean-bottom deployment (four stations, three weeks, 45 earthquakes)". There are now two (Alaska, 30 earthquakes).

E3. **Table I and evidence table OBS link rows are out of date.** Line 100 "OBS earthquake list at recall 0.95 (1-40/day) <=0.32 KB/day" and line 235 "1-40 candidates/day (<=0.32 KB/day)": X120 gives 7-413/day, max 3.30 KB/day (LT13).

E4. **Discussion contradicts the design rule and Section VI-B.** Line 320: "A user who knows the events (a seismologist querying earthquakes at a seismometer) can use page-local starts". This conflicts with line 177 (page-local only for checked query types) and line 285 ("Earthquakes are therefore not a query type for which page-local detection is safe in general").

E5. **Evidence-table group headers.** Line 218 "Earthquakes (Prop. P: no loss expected)": for Alaska, X119b predicted a loss (larger rho_E). Line 226 "Calls (Prop. A: loss, recovery expected)": the loss is Prop. P's subject; Prop. A covers only the recovery.

E6. **Line 288** "Proposition~P is supported by the seismometer data": Alaska E2 was not supported.

E7. **The rho_E narrative contradicts X119c.**
- Line 147 says the loss is large "for short, loud, rare events", and line 148 says short calls are "the opposite" of earthquakes (implying large rho_E). X119c gives whale rho_E 0.004-0.05, the smallest of all units, with the largest losses.
- Line 285 says codas "raise rho_E" at Alaska. X119c/X119b give Alaska 0.14-0.27 against a Cascadia median of 0.38 (Q1 not supported).
- The heading of Section VI-B ("when they do not dominate the page") rests on the same story.

E8. **Abstract** "Neither rho_E nor three other measures predicted the size of this loss across 18 units": the three proxies were tested on 5-7 units (line 148).

E9. **Alaska warm-up 0.80x is one station.** Line 285 does not disclose that it is set by LT13 (0.42; the other three are 1.0), unlike the G10B caveat for Cascadia (line 282). "Matched or beat" (line 54) holds, but "0.80 times" reads as a general saving.

E10. **Conclusion** (line 330) "changed about 1 % of coincidence triggers without changing their recall": recall vs deep pages was measured only for the fixed-start schedule (line 304), not for the continuous warm-up.

E11. **Conclusion** "kept the streaming trigger's accuracy ... on whale calls": the registered new-file unit lost 0.030, outside the registered 0.02 margin (line 294).

E12. **Duplicate label** `\label{sec:eval:calls}` (lines 291-292), reported in main_iotj.log as multiply defined.

E13. **Data Availability** (line 334) omits the AACSE / XO data, which the evaluation uses (X120).

E14. **Prop. P "exactly" (abstract, line 55)** is exact relative to s_B by construction, not relative to the streaming state. The proof also ignores that page-local and streaming baselines differ ("up to the input both runs share").

E15. **Cost section units** (line 314): the 1 kHz figures include flash reads, while the 100 Hz figures split flash and compute. The text does not say so.
