# Review J13 (methodology): "Adaptive Event Detection on Archived Flash Pages: Why Page-Level Normalization Fails, Three Exogenous Starts, and a Read-Path Datapath" (IEEE Sensors Journal)

Reviewer focus: signal detection (CFAR, adaptive thresholds, STA/LTA, recursive estimators), bioacoustic event detection, experimental methodology and statistics.
Material read: main_sensj.pdf/.tex, supplement.pdf, SPEC/experiments.md (X55-X99 rules), results/X55, X62, X66, X81, X82, X91, X93, X97, X98, X99 (+ X60 extents), host/exp2 code (core.py, r1.py, x98.py, x99.py, dets.py, x60.py).
Re-analyses by the reviewer (exploratory, outputs in the session scratchpad only; no tracked repository file changed, only the ignored bytecode cache host/exp2/__pycache__ was touched by imports): (i) per-structure recall tables from X98_curves and X99_curves; (ii) a new "guard-page" start arm run on the X99 trials and on the X98 trials with the authors' own pipeline (same front end, matching, merging, envelope interpolation and leave-one-unit-out structure selection; REF, page-local, G1 and G2 reproduce the X98 and X99 tables exactly).

## 1. Summary

The paper argues that when a recursive adaptive detector (EMA baseline b, EMA mean-absolute-deviation scale s, threshold k C s) is run on archived flash pages with a query-time configuration, starting the recursion from the page's own statistics ("page-local") loses recall because the page's events inflate their own scale (CA-CFAR self-masking). Evidence is a sequence of pre-registered tests on BirdVox-full-night (one night, six units), with the strongest being X98 (300 fresh 64-page segments per unit, recall at exactly 10x the true-event bytes, per-unit oracle operating point): page-local -0.191 (-0.248 to -0.135) against a page-scoped stateful reference, and X99 (extended Ts grid to 65,536, 96-page warm-up reference): -0.132 (-0.181 to -0.084). It then compares three "exogenous" starts (stored 17-value sketch of page j-1, converged warm-up, bounded lookback L pages), concludes that lookback L = 2 beats the sketch (+0.045) and approaches the reference, and presents a read-path datapath (state slots, keep bit, page buffer with reversed replay, STA/LTA lane) that is bit-exact in RTL and on an FPGA board.

The paper is unusually candid: failed controls, failed predictions, the oracle nature of the byte matching, and the single-night limitation are all disclosed. The main loss result is real within this night and robust to budget, reference, grid extension and fixed-point arithmetic. However, (a) the paper's explanation of why lookback works is not what the data show, and the central design comparison (lookback vs sketch) is confounded: the reviewer's re-analysis shows that a zero-read start from page j-2's statistics, i.e. a stored sketch with a one-page guard gap, recovers about four fifths (X98 segments) to all (X99 segments) of lookback L = 2's advantage over the page j-1 start, lying within 0.01 of L = 2 and at or above the converged stateful reference; (b) the evaluation objective is inconsistent (decision equality with the stateful detector, R6, is the stated objective; recall is what is measured; and several bounded starts beat the stateful detector on recall); (c) the effect is specific to a page short relative to the scale time constant and disappears with 4-page normalization windows, and the generality claimed by the title rests on one night.

## 2. Correctness of the analysis

**Observation 1 (window).** Correct and essentially definitional: an IIR recursion is not a function of a bounded window. The quantitative part (decisions coalesce after W = 4/16/>32 pages at Ts = 512/2,048/8,192) is an observation on the design signals in Q.16, not on flight calls, and not on the float model used for every BirdVox result. The paper uses it to call the converged warm-up "exact in practice"; on BirdVox this has not been checked.

**Proposition 2 (lookback converges).** I re-derived it. With a = 1 - 1/Ts, c = 1 - 1/Tb, e_s(n) = a e_s(n-1) + (|y-b_n| - |y-b*_n|)/Ts, and the sum (1/Ts) sum_i a^(n-i) c^i |e_b(0)| = c Tb/(Ts-Tb) (a^n - c^n) |e_b(0)| <= a^n Tb/(Ts-Tb) |e_b(0)| for Tb < Ts. Equation (2) is correct. For Tb >= Ts the stated form (n/Ts)(1-1/Tb)^n |e_b(0)| is a valid but loose upper bound (exact for Tb = Ts); the general form is about (1-1/Tb)^n Tb/(Tb-Ts) |e_b(0)|. The decision-perturbation condition is correct.

The problem is relevance, not algebra. The contraction factor (1-1/Ts)^(LP) at the structures the held-out selection actually picks is:

| Ts | L = 1 | L = 2 | L = 4 | L = 8 |
|---|---|---|---|---|
| 8,192 | 0.78 | 0.61 | 0.37 | 0.14 |
| 32,768 | 0.94 | 0.88 | 0.78 | 0.61 |
| 65,536 | 0.97 | 0.94 | 0.88 | 0.78 |

In X98 both the reference and G2 select (Tb = 32, Ts = 8,192); in X99 G1 and G2 select Ts = 65,536 in all 12 held-out folds (results/X99_extended.md). At those structures lookback L = 2 removes 6 % to 39 % of the start error. Prop. 2 therefore does not explain why L = 2 reaches (in fact exceeds) the reference. The L = 2 detector the data favour is, to a good approximation, "scale taken from page j-2's statistics and nearly frozen", not "a recursion that has converged to the state". The sentence "lookback approaches the reference as L grows" (Sec. VI) is supported only in the weak sense that |diff| shrinks from L = 2 to L = 8; recall itself is non-monotone in L (X99: -0.029, +0.028, -0.007, +0.003 for L = 1, 2, 4, 8), and the registered prediction "G_L approaches REF as L grows" was in substance a monotonicity prediction.

**Proposition 3.** Correct under its assumptions (the lower bound s_n >= a^n s_0 is conservative; the ripple term is stated). As the authors concede, its regime (rho >= 0.51 at Ts = 8,192, k = 3) is irrelevant to flight calls. It occupies space without explaining the finite-strength losses measured. Its STA/LTA counterpart failed its registered check (0/12); the post hoc kappa-free form should not be presented as support.

**"Robust statistics gain nothing" (Sec. V).** The justification (mean / (1.18 x MAD) = 1.00 on pages without calls) speaks to the background, not to the pages that matter. If calls fill about 6 % of a page, as the paper states, a median/MAD start (50 % breakdown) should be almost uncontaminated, whereas the mean-absolute-deviation start is inflated by about rho kappa A. Yet the median start loses as much as the mean start (-0.19 / -0.20 in Table II). Either the calls occupy much more of the page than the extent estimator says, or the loss is not driven by the calls' own samples in the way described. The paper does not confront this. Note also that the extent estimator used for "0.06 of a page" and for the oracle mask (x60.call_extents: envelope above max(peak - 20 dB, floor + 3 dB)) returns a single sample for 60 of 338 calls (18 %): those are calls whose 5 ms RMS envelope never exceeds floor + 3 dB, so the median of 5 ms (0.06 page) mixes durations with non-detections. Among calls with a valid extent the median is 6.8 ms (IQR 4 to 38 ms), and 17 % exceed 50 ms (> 0.6 page). The "0.06 of a page" figure should not be used as a duration.

**Metric definition.** Bytes = 8 per event + 2 x union of 128-sample windows (core.nbytes); true-event bytes apply the same formula to the annotation times. "10x the true-event bytes" therefore means roughly 10 alarms per annotated call, so precision is capped near recall/10 by construction. The sentence "Precision ... is low for every detector, 0.06 ..., as expected for an amplitude detector on tonal calls" attributes to the detector what is mostly a property of the chosen operating point.

**Inference.** Six units, 95 % t-intervals (5 df), exact sign-flip p (minimum 0.031). This is appropriate as a unit-level test, but: units carry 35 to 155 scored calls in X99 (binomial SE for unit 01 about 0.08), no weighting or within-unit variance is used, and the six units share one night, so "lower in all six units" is replication across microphones/sites, not across conditions. X81 uses segment/call bootstraps (p = 0.0000), inconsistent with the unit-level inference everywhere else, and its conditional-miss metric is computed only on calls the reference finds, which by construction cannot show a start finding calls the reference misses (L = 2 does).

## 3. Experimental support per main claim

**C1. Page-level normalization loses recall on flight calls.** Strongly supported within this night: X55, X62, X98, X99 all show a loss with all six units negative in X98/X99; the loss persists at 3x-20x budgets (Fig. 1, exploratory), under the Q.16 integer model (X69), and above a chance baseline (X91). Qualifications the paper underweights: (i) the size varies between draws: the two matched-bytes estimates are -0.191 (X98) and -0.132 (X99), and the difference is not the grid extension (at the same structure, Tb 32 / Ts 8,192, page-local recalls 0.203 in X98 and 0.250 in X99, the reference 0.391 and 0.388), so it reflects the segment draw and scoring window; a between-draw shift of 0.06, as large as either interval's half-width, should be stated, and the abstract leads with the larger value; (ii) it depends on the normalization window relative to the call scale: X56 (page length) gives -0.23 at 43 ms and -0.02 at 341 ms, and X99's aligned 4-page block gives -0.026 (-0.060 to +0.008); (iii) on independent data the pooled post hoc estimate is -0.054, a quarter of the BirdVox effect, and the only judged independent test was not judged (7/16 feasible units); (iv) page-local recall is within the chance 95 % quantile in several units of X91 (01, 05, and at the boundary in 02 and 10). The title's general "Why Page-Level Normalization Fails" is not supported; "fails for 85 ms pages on BirdVox flight calls" is.

**C2. The cause is the page's own events in the start (endogeneity).** Partially supported. X66 (call mask beats matched random mask by +0.127, all units) is the strongest evidence. Against it or unexplained: the median start fails as much as the mean (Sec. 2 above); the random-mask check failed outside BirdVox (X82, -0.080); the oracle mask is reported as recovering the loss "+0.02" against the events-across-pages reference while against the paper's own primary page-scoped reference it leaves -0.059 (-0.121 to +0.003; X66) and Table II's -0.04 / -0.06; the X81 surrogate (exogenous, larger error) misses fewer calls than the real previous-page start (0.23 vs 0.32), so it is not a matched control; and the claim "Exogeneity is necessary but not sufficient" is contradicted by X99's endogenous 4-page block (-0.026, n.s.) and by X56. A coherent reading of all the evidence is CA-CFAR's: what matters is contamination of the reference window by events at or near the cell under test, which is reduced either by dilution (longer window) or by a guard gap, and exogeneity in the paper's sense is neither necessary nor sufficient.

**C3. Of the exogenous starts, lookback L = 2 beats the stored sketch at matched bytes and approaches the reference; a converged warm-up is exact and cheap.** Not supported as an architectural conclusion. X98 Q2 (sketch - L2 = -0.045, -0.078 to -0.012) is a correct registered result, but the two arms differ in two ways at once: lookback replays the recursion, and it takes its start statistics from an older page (j-2 instead of j-1). The reviewer separated the two (Section 4, M1): a zero-read start from page j-2's statistics beats the page j-1 start (X98 segments +0.032, X99 segments +0.069; no unit lower in either set) and lies within 0.01 of lookback L = 2 (-0.009 on X98, +0.012 on X99). Most of the advantage is the gap, not the replay. The "converged warm-up is exact" claim is checked only on design signals in Q.16; on BirdVox the converged stateful detector (X99 REF, 96-page warm-up) recalls no more than L = 2 at every structure with Ts >= 8,192, and 0.03 to 0.06 less at Tb = 128 (per-structure table in M1), so being "exact" with respect to it is not the accuracy optimum for these data.

**C4. Within-page remedies fail.** Supported for the remedies tried, but the registered remedy was weak by construction: self-censoring at the detection knob can only change pages where the first pass already crossed k (X97 shows identical recall in every unit; 65 TP changes over 68,040 rows). The informative arm, censoring at 3, was a side report (+0.05). OS-CFAR/trimmed-mean starts with lower censoring thresholds, and minimum-statistics noise estimators, were not tried.

**C5. Same loss for recursive STA/LTA.** The loss replicates (X93: -0.347, -0.563 to -0.131; page-local recall 0.00 in unit 01). The remedy does not: L = 2 lies -0.122 (-0.342 to +0.099), with unit 01 at 0.15 vs 0.62. The STA/LTA lane's accuracy rationale therefore rests on a remedy that did not work for STA/LTA.

**C6. Datapath supports all three starts, bit-exact.** Verification is thorough (284/284 board runs, 74 trials, page-alone = within-request). Out of my scope beyond noting that if M1 holds on fresh data, the slot/replay machinery buys about 0.01 of recall on these data over a write-time sketch read with a one-page gap, which needs no extra reads.

## 4. Major issues (most severe first)

**M1. The lookback-versus-sketch conclusion is confounded with the age of the start page; a zero-read guard-gap start recovers most or all of lookback's advantage, and the paper's account of why lookback works is not what happens.**

Evidence from the authors' own curves. Per-structure recall at exactly 10x (each unit's own operating point, mean of six units):

X99 (128-page trials, scored pages 96-127):

| structure | REF (96-page warm-up) | G1 | G2 | G4 | G8 | B4 | page-local |
|---|---|---|---|---|---|---|---|
| Tb 32, Ts 8,192 | 0.388 | 0.356 | 0.390 | 0.390 | 0.391 | 0.352 | 0.250 |
| Tb 128, Ts 8,192 | 0.377 | 0.343 | 0.408 | 0.389 | 0.379 | 0.362 | 0.259 |
| Tb 128, Ts 32,768 | 0.370 | 0.362 | 0.410 | 0.386 | 0.383 | 0.356 | 0.256 |
| Tb 128, Ts 65,536 | 0.360 | 0.366 | 0.416 | 0.385 | 0.382 | 0.355 | 0.256 |

X98 (64-page trials): D2p 0.391 vs G2 0.417 at (32, 8,192); 0.386 vs 0.409 at (128, 8,192); 0.373 vs 0.398 at (512, 8,192).

L = 2 is at or above the converged stateful reference at every structure with Ts >= 8,192 in both data sets (by 0.002 to 0.056), and L = 4, 8 mostly lie between them. At the selected structures Prop. 2 removes at most 39 % of the start error (Section 2). The reviewer then added the arm the design comparison is missing: P_g = start from the mean and mean |y - m| of page j-g, run (1) on page j only, zero extra reads (the 17-value sketch reproduces such statistics closely: X98 Sa 0.372 vs Sk 0.376).

Re-analysis on the X99 trials (same selection as X99 metric (a); REF and G2 reproduce X99 exactly):

| start | recall per unit (01, 02, 03, 05, 07, 10) | mean | vs REF (95 % t), sign-flip p |
|---|---|---|---|
| REF, 96-page warm-up | 0.269, 0.225, 0.508, 0.444, 0.298, 0.585 | 0.388 | - |
| lookback L = 2 (G2) | 0.256, 0.219, 0.570, 0.465, 0.345, 0.641 | 0.416 | +0.028 (-0.006, +0.062), 0.125 |
| page j-1 statistics (P1) | 0.254, 0.146, 0.494, 0.401, 0.231, 0.629 | 0.359 | -0.029 (-0.076, +0.018), 0.188 |
| page j-2 statistics (P2, zero reads) | 0.282, 0.217, 0.576, 0.475, 0.375, 0.643 | 0.428 | +0.040 (+0.005, +0.075), 0.062 |
| page j-3 statistics (P3) | 0.229, 0.195, 0.556, 0.525, 0.356, 0.622 | 0.414 | +0.026 (-0.027, +0.078), 0.250 |
| page j-4 statistics (P4) | 0.221, 0.216, 0.480, 0.438, 0.323, 0.621 | 0.383 | -0.005 (-0.038, +0.028), 0.688 |

P2 - P1 = +0.069 (+0.021 to +0.117), higher in all six units; P2 - G2 = +0.012 (-0.001 to +0.026), five of six higher, one -0.001. Per structure, P2 >= G2 at four of the five structures run (e.g. 0.428 vs 0.416 at Tb 128, Ts 65,536; 0.406 vs 0.408 at Tb 128, Ts 8,192).

Re-analysis on the X98 trials (1,800 segments, disjoint from X99; X98 grid Tb {32, 128} x Ts {2,048, 8,192}; REF = D2p, page-local, G1 and G2 reproduce X98 exactly: 0.391, 0.200, 0.374, 0.417):

| start | recall per unit | mean | vs REF (95 % t), p |
|---|---|---|---|
| lookback L = 2 (G2) | 0.230, 0.289, 0.544, 0.398, 0.393, 0.647 | 0.417 | +0.026 (-0.006, +0.057), 0.125 |
| page j-1 statistics (P1; X98's sketch Sa: 0.372) | 0.191, 0.281, 0.526, 0.335, 0.325, 0.599 | 0.376 | -0.015 (-0.053, +0.023), 0.438 |
| page j-2 statistics (P2, zero reads) | 0.224, 0.283, 0.537, 0.397, 0.379, 0.629 | 0.408 | +0.017 (-0.015, +0.048), 0.250 |
| page j-3 statistics (P3) | 0.195, 0.264, 0.554, 0.357, 0.379, 0.623 | 0.395 | +0.004 (-0.033, +0.041), 0.875 |

Here P2 - P1 = +0.032 (+0.007 to +0.056, all six units >= 0) and P2 - G2 = -0.009 (-0.015 to -0.002, all six units lower, by at most 0.018). So on X98 the one-page gap accounts for about four fifths of lookback's advantage over a page j-1 start (0.032 of G2 - P1 = 0.041); the replay adds about 0.01. Adding Ts = 32,768 to the X98 grid, P2 - G2 = -0.003 (-0.008 to +0.003), and G1 and P1 rise to the reference (0.394, 0.395 vs 0.393), so part of the sketch's deficit in X98 is also the truncated grid.

Caveats: these arms are exploratory, run by the reviewer on segments whose results were already known, and P_g uses exact page statistics, which the 17-value sketch approximates (X98: Sa 0.372 vs Sk 0.376). They are enough to show that X98 Q2 does not isolate lookback's replay from the age of the start page, not to establish the guard-gap sketch as superior.

Interpretation (hypothesis). This looks like the guard-cell effect of CA-CFAR: page j-1 carries call energy correlated with page j (calls straddling the boundary, which the valid-extent distribution in Section 2 makes plausible, and temporally clustered calls), so a reference window adjacent to the cell under test is contaminated; a one-page gap removes most of it, and older windows (j-3, j-4) start to lose to non-stationarity. The same mechanism would explain why the stateful reference, whose Ts = 8,192 memory always includes the adjacent pages, recalls less than L = 2 and P2 at long Ts.

Consequences. (a) "Two pages of lookback recall more than the stored sketch" is mostly a statement about j-2 versus j-1, not about lookback versus sketch. (b) A sketch read with a one-page gap is also query-independent by construction (it is a function of page j-2's stored values and page j) and reads nothing; on these data it is within 0.01 of lookback L = 2 (below it on X98, above it on X99). Under the paper's own R1-R3 that changes the cost-accuracy trade-off of Sec. VI. (c) The design guide (Sec. VI), Table III, contribution 2, and the accuracy rationale of the state slots must be revised or re-tested. (d) Prop. 2 should not be offered as the reason lookback works.

Revision: add guard-gap arms (stored sketch of page j-g, g = 1..4; block statistics over pages j-g-B+1..j-g) and lookback with a guard gap; register them on a fresh draw (ideally a fresh night) with the final detector set; report decision agreement and recall. Reframe the start problem in CFAR terms (reference-window length, guard gap, censoring) and cite the guard-cell literature. If the guard-gap sketch holds, the architectural contribution shifts from "lookback slots" to "write-time sketch plus a read-path detector", which is a cheaper and arguably stronger result.

**M2. The accuracy objective is inconsistent: R6 (decision equality with the stateful detector) is the stated objective, recall is the measured one, and on these data they disagree.**

The paper defines accuracy as equality with the whole-log stateful answer (R6), calls the converged warm-up "exact", and describes lookback as converging to that state. But the measured outcome is recall against labels, and several bounded starts (L = 2 in all four BirdVox tests; P2 and P3 in the reviewer's re-analysis) exceed the stateful detector on recall in point estimate. Decision agreement with the stateful detector on flight calls is never reported, and at the selected Ts it cannot be high for L = 2 (Prop. 2: 61 % to 94 % of the start error remains). The reader cannot tell whether the paper is optimizing fidelity to a reference detector (an engineering requirement: a node agreeing with a host-side reference) or detection performance (a scientific claim), and the hardware design decisions are justified by mixing the two.

Revision: separate the two objectives explicitly. For fidelity: report per-page decision disagreement with a long-warm-up stateful detector on BirdVox for every start (page-local, P_g, G_L, warm-up W) at the selected structures. For detection: report recall/precision curves (or recall over a budget range with a single summary such as area under the recall-bytes curve) against labels, and stop calling a start "approaching the reference" when it exceeds it. Rename R6 or drop it as the accuracy objective.

**M3. Generality: one night, a page length that is short relative to the scale time constant, and grid-dependent effect sizes.**

All registered evidence for the loss comes from six units on one night; X98 and X99 are fresh segments of the same recordings, drawn after the operating point and reference were chosen on them. The effect depends strongly on the ratio of the normalization window to Ts and call duration: -0.23 at 43 ms pages, -0.02 at 341 ms (X56); 4-page block -0.026 (X99). Real NAND parts have 2-16 KB pages and recorders sample at 16-96 kHz, so the regime is device-specific. The two matched-bytes estimates differ by 0.06 between draws (-0.191 in X98, -0.132 in X99; not a grid effect, see C1), and the abstract leads with the larger. In X99 the lookback family still selects the grid edge (G1 and G2: Ts = 65,536 in 12 of 12 folds; at that Ts they use an effectively frozen scale from page j-L's statistics). The registered X99 prediction that more than half of selected Ts would be >= 32,768 failed (13 of 48); the paper reports only that the reference's optimum is interior.

Revision: retitle and rescope ("on short pages", "on flight calls") and give both matched-bytes estimates in the abstract (or a pooled one). State the page-length/Ts dependence as a result (X56, B4) with a figure, and give the reader the window length below which page-level normalization is safe on these data. Either run a judged confirmatory test on a different night/site (BirdVox-DCASE or another full-night set with point annotations) with the final detector set, or restrict all generalizing language. Report X99's failed Ts prediction and the grid edge for the lookback family.

**M4. The operating regime and the metric limit what the numbers mean for bioacoustic detection.**

(i) The primary metric uses a per-unit oracle operating point (the knob is read off the held-out unit's own envelope at exactly 10x). The text now says so, but the abstract says only "output bytes matched", and the transferred-threshold results are reported selectively: under X99 metric (b), lookback L = 1 loses -0.057 (-0.099 to -0.016) and the 4-page block -0.073; only page-local's -0.185 is in the paper. (ii) At about 10 alarms per call, precision is capped near recall/10, and page-local detection is within the chance 95 % quantile in several units (X91). (iii) The detector is a broadband 2-9 kHz amplitude detector with recall about 0.4 at that budget; 18 % of annotated calls never rise 3 dB above the floor in its envelope. Bioacoustic practice for flight calls uses band-limited spectro-temporal energy or PCEN front ends. PCEN is itself a recursive EMA normalizer (cited as [23]) and would be the most relevant second detector: if its smoother is started from page statistics, does the same loss occur, and does a guard gap fix it?

Revision: report the full table under metric (b) for every start; add precision-recall (or recall vs bytes over 1-50x) with confidence bands for the main comparison; state the oracle operating point in the abstract; add a PCEN-type (or band-energy) detector arm. Report the share of annotations that are undetectable at any threshold and score recall also on the detectable subset.

**M5. Mechanism statements contradict parts of the evidence, and the reference changes between statements.**

"Exogeneity is necessary but not sufficient" (Sec. V) is contradicted by the endogenous 4-page block (X99) and by X56. "Masking the calls recovers the loss (+0.02)" uses the events-across-pages reference, while the paper's primary reference is page-scoped (-0.059 there; X66). The median-start result is unexplained under the stated contamination mechanism (Section 2). B4 is not a pure block normalization: it starts at the block's first page and runs the recursion over up to three earlier pages, and for the first page of a block it reads three pages ahead, so it mixes block statistics, lookahead and lookback; its comparison with G2 does not isolate anything. The X81 surrogate is not error-matched and its inference is over calls, not units.

Revision: use one reference (the long-warm-up page-scoped stateful detector, or labels only) for every mechanism number; remove or qualify the "necessary" claim; explain the median-start result (e.g. by reporting the scale inflation of mean vs median starts on pages with calls, by call SNR and duration); redefine block normalization as a causal block of the B pages ending at j-g, without run-on, so it is a clean dilution arm.

**M6. Sequential, review-driven testing on the same data; registration cannot be verified; no multiplicity control.**

The ledger lists about 40 registered tests and 15 smoke tests written and run in about two days, each designed after the previous result and, for X97-X99, after a reviewer's report. X98 and X99 were designed with full knowledge of the effect sizes on the same night; the budget was fixed after an exploratory re-analysis; the reference was switched after a failed control. The rules live in a private repository. No multiplicity correction is applied across a family of more than 40 confirmatory criteria; the "one primary claim per data set" rule is post hoc for a paper whose abstract reports six registered comparisons. The six-unit equivalence margin of 0.05 is narrower than the six-unit half-width (about 0.06), so equivalence tests could not pass, which the paper acknowledges but still runs.

Revision: put the final protocol (data, the final detector set including guard-gap arms, metric, reference, margins, decision rules) in a public time-stamped registry before running it on a new night or site; apply Holm within the confirmatory family of that test; size the equivalence margin from a power calculation on X98/X99 variance or use more units.

## 5. Minor issues

1. Abstract: say "per-unit oracle operating point at ten times the true-event bytes"; give both matched-bytes estimates (-0.191, -0.132).
2. Abstract and Sec. V: "two pages of lookback ... lay +0.026 from the reference" is presented as closeness; it is a point estimate above the reference in all four BirdVox tests (X55 +0.05, X62 +0.04, X98 +0.026, X99 +0.028). Say so and explain it (M1).
3. Table II mixes references across columns (registered: events across pages; others: page-scoped). Use one reference or split the table.
4. Prop. 2 for Tb >= Ts: give the general bound; note it is loose.
5. Prop. 3 and the tone-burst checks could move to the Supplement; they do not bear on the measured losses.
6. "A single flight call fills about 0.06 of a page": the extent estimator returns one sample for 18 % of calls; report the valid-extent distribution (median 6.8 ms, IQR 4-38 ms, 17 % > 50 ms) or a spectrogram-based duration.
7. Precision sentence (Sec. V): attribute the low precision to the 10x budget (precision <= about recall/10), not to tonal calls.
8. FX (fixed threshold) is a night-constant per-unit level evaluated with a per-unit oracle knob; it supports "some adaptation is needed" but not R4's need for fast adaptation. Report the slow-adaptation optimum per family instead.
9. X91: report per-unit chance quantiles in the text; page-local is not above the 95 % chance quantile in units 01 and 05.
10. X81: conditional miss among reference-found calls cannot credit a start for calls the reference misses; report unconditional recall alongside.
11. Units have 35-304 scored calls; give per-unit binomial intervals in the Supplement, or a cluster bootstrap over segments within units as a sensitivity analysis.
12. X93 page-local recall 0.00 in unit 01: check whether this is a selection artefact (structure chosen on other units) and report the per-unit structures.
13. Sec. VIII "Independent recordings": in X75 the L = 2 equivalence (+0.000) may be driven partly by folds where both chose Ts = 512 and the starts nearly coincide (the paper notes Ts = 512 in three of four such folds); report it on the folds with Ts >= 2,048 as well.
14. The STA/LTA lane: say explicitly that the remedy was not shown for STA/LTA (L = 2: -0.122, -0.342 to +0.099).
15. The design signals with injected half-sine pulses at five times the median page noise and "matched held-out recall 0.95" are a different metric regime from flight calls; keep them out of Table II's flight-call columns or label the column as exploratory synthetic.
16. Data availability "will be released with the final version": reviewers need the code and trial lists now to verify registration claims.

## 6. Decision probabilities

Current manuscript:

| reject | major revision | minor revision | accept |
|---|---|---|---|
| 35 | 55 | 8 | 2 |

The rigor of disclosure will earn a major revision from most reviewers. A reviewer who finds that the design recommendation is confounded (M1), that the objective switches between fidelity and recall (M2), or who reads the general title against one night and 85 ms pages (M3), will lean to reject. For Sensors J, the dense ledger-style prose and the heavy hardware section in a methods-first paper also cost goodwill.

If M1-M3 were resolved (guard-gap arms registered and run on fresh data with the conclusion revised accordingly; fidelity and detection objectives separated with decision-agreement numbers; rescoped title, both estimates in the abstract, page-length dependence reported, and either a judged second night/site or restricted claims):

| reject | major revision | minor revision | accept |
|---|---|---|---|
| 10 | 42 | 40 | 8 |

## 7. Single most valuable change

Add the guard-gap starts (stored sketch of page j-g for g = 1..4, and block statistics ending at j-g) to a pre-registered test on fresh data, ideally a different night or site, together with lookback, the long-warm-up reference and page-local, under one reference and both the oracle and transferred operating points. In the reviewer's re-analysis of the authors' own data, a zero-read start from page j-2 lies within 0.01 of lookback L = 2 (-0.009 on the X98 segments, +0.012 on the X99 segments), at or above the stateful reference, and above the page j-1 start in every unit of both sets. If that holds on fresh data, the paper's design guide, its explanation, and the justification for the state-slot hardware all change; if it does not, the lookback recommendation becomes much more convincing. Either way the paper's central practical claim is currently untested against its most obvious competitor.
