# Review J14 (methodology): "Adaptive Event Detection on Archived Flash Pages: Why Page-Level Normalization Fails, Three Exogenous Starts, and a Read-Path Datapath" (IEEE Sensors Journal)

Reviewer profile: signal detection (CFAR, adaptive thresholds, STA/LTA, recursive estimators), bioacoustic event detection, experimental methodology and statistics. Material read: main_sensj.pdf/.tex, supplement.pdf, SPEC/experiments.md (X97-X100 rules), results/X55, X60, X62, X66, X91, X93, X97, X98, X99, X99b, X100 reports, and host/exp2 (r1.py, core.py, x52.py, x60.py, x100.py). Re-analyses below are mine. They use the authors' curve files and a re-implementation of `r1.interp_held_out` / `envelope_at` that reproduces the published X98 and X100 numbers exactly at 10x (X98: -0.191, -0.020, -0.017, +0.026, -0.015; X100: -0.073, -0.009, +0.005, -0.008). They are exploratory.

## 1. Summary

The paper deals with a recursive adaptive detector (a running-mean baseline b and a mean-absolute-deviation scale s, threshold k*sqrt(pi/2)*s) that runs over 4 KB flash pages (2,048 samples, 85 ms at 24 kHz), with its configuration chosen at query time. It claims that (i) restarting the recursion on every page from that page's own statistics ("page-local") costs recall because the page's events raise their own threshold; (ii) three "exogenous" starts (a stored 17-value sketch of page j-1, a converged warm-up, and lookback over L earlier pages) recover the loss; (iii) the starts differ in cost and determinism, which gives a design guide; and (iv) a read-path datapath supports all three, is bit-exact in RTL and on an FPGA with a flash emulator, and scans a night faster than a static Cortex-M4 bound at similar estimated energy, but only with clock gating that is not implemented.

The evidence is BirdVox-full-night (six units, one night) and several registered tests. The headline X98 result has bytes matched at 10x the true-event bytes: page-local -0.191 (-0.248 to -0.135) against a page-scoped stateful reference, lower in all six units. An independent NBM replication (X100) gives -0.073 (-0.088 to -0.057). There are also mask controls, a chance baseline, a self-censored start, a recursive STA/LTA variant and a propositional analysis. The disclosure is unusually complete, and the ledger of failed and inconclusive tests deserves credit.

My main conclusions:

- The page-local loss is robust on BirdVox. In my re-analysis it holds at every budget from 2x to 40x (-0.137 to -0.216, 6/6 units at each budget), and it replicates on NBM.
- The comparisons among the exogenous starts are confounded with structure selection. These comparisons carry the design guide, the abstract's NBM sentence and the "lookback converges" story, and their headline numbers come from the held-out time-constant choice, not from the start. On NBM every detector selects T_s = 512 at 10x. That is a quarter of a page, so lookback is identical to the reference by construction. At the time constants where the question is non-trivial (T_s >= P), the sketch and page j-2 starts lose 0.055-0.059 on NBM (6/6 folds), not "within 0.01".
- Several mechanism statements contradict the authors' own controls. Their sizing of the calls relative to the page rests on a degenerate extent estimator.

## 2. Correctness of the analysis

**Eq. (1) and the detector.** These are consistent with the code (`dets.ema`, `core.events`). C = sqrt(pi/2) converts a mean absolute deviation into a standard deviation only for a Gaussian background. The paper says this, but then calls k "standard deviations of a Gaussian background" on bioacoustic data that are not Gaussian. This is harmless because k is re-selected per detector.

**Observation 1 (window).** The exact-arithmetic statement is correct and close to trivial for an IIR recursion. The fixed-point coalescence (W = 4/16/>32 pages for T_s = 512/2,048/8,192) is empirical and was measured on the design signals only. The paper is inconsistent about W: the abstract and the Table II note say "2 to more than 32", while Section IV and Table III say "4, 16, more than 32".

**Proposition 2 (lookback converges).** I re-derived it. With e_b(n) = (1-1/T_b)^n e_b(0) and ||y-b|-|y-b*|| <= |e_b|, the sum gives |e_s(n)| <= a^n |e_s(0)| + c T_b/(T_s-T_b) (a^n - c^n) |e_b(0)|, where a = 1-1/T_s and c = 1-1/T_b. This is bounded by Eq. (2) for T_b < T_s. The T_b >= T_s variant ((n/T_s) c^n) is a valid bound. The decision-perturbation condition |y-b*-kCs*| <= |e_b| + kC|e_s| is correct.

The proposition is right but quantitatively uninformative at the configurations actually selected, and the paper never gives the factor. For L = 2 and P = 2,048, the contraction factor (1-1/T_s)^{LP} is:

- T_s = 8,192 (the reference's choice in every BirdVox unit): exp(-0.5) = 0.61.
- T_s = 32,768 (lookback's held-out choice in 4/6 units in X99b, and 6/6 for L = 1): exp(-0.125) = 0.88.
- T_s = 512 (every detector's choice on NBM at 10x): exp(-8) = 3e-4.

So on BirdVox lookback L = 2 keeps 61-88 % of page j-2's start error. It does not "converge to the state". It works because its start comes from an earlier page. On NBM it coincides with the reference whatever the data. The sentence "lookback's state error contracts by (1-1/T_s)^{LP}" in the contributions implies a mechanism that is not what operates at the selected time constants.

**Proposition 3 (arbitrarily strong events missed).** I checked it, including the numerical claims. With kC*kappa = 3 x 1.2533 x 0.604 = 2.27, the condition 2.27 rho exp(-rho P/T_s) > 1 never holds for T_s <= 2,048 and first holds at rho ~= 0.50 for T_s = 8,192. Both statements are correct. It is a CFAR-style capture argument and is fine as stated. It does not bear on any data set in the paper, and the authors concede this ("a finite-strength regime that Proposition 3 does not size").

The sizing argument "a single flight call fills about 0.06 of a page" is not reliable, though. It comes from `x60.call_extents`. That function takes the envelope above max(peak - 20 dB, floor + 3 dB) of a 5 ms RMS envelope. When the call's peak envelope does not exceed floor + 3 dB, it returns an extent of one sample. In results/X60_mechanism_extents.json, 61 of 338 calls (18 %) have a one-sample extent, and 21 % are shorter than 1 ms. The median of 5 ms is the duration of the high-energy core of the detectable calls. It is not the call duration. Flight calls typically last tens of milliseconds, which is a substantial share of an 85 ms page. The sentence should be withdrawn or re-measured; see M3.

**Statistics.**

- t intervals with 5 df over six units and exact sign-flip tests are appropriate. With six units, p = 0.031 is the floor, and the text says so once. It should say so wherever "p = 0.031" appears, because it appears for nearly every comparison.
- Equivalence is judged by a 95 % CI inside +/-0.05. That is TOST at alpha = 0.025 per side (conservative), and should be stated.
- Recall is pooled per unit (x52.group_pooled). X55 has only 22-67 calls per unit (252 in total), so per-unit binomial SEs are 0.06-0.10. The between-unit t interval absorbs this, but a call-level sensitivity analysis (mixed model or call bootstrap within unit) would help.
- The "matched bytes" metric reads each detector at its own best knob on the held-out unit (an oracle threshold; only the structure is held out). It is a fair Pd-at-fixed-output comparison. It is not a deployable number. The transferred-threshold figure (metric b) should accompany every headline. It is given for X99 and X100 but not for X98, the abstract's number.
- Precision (0.03-0.06) is mechanically fixed by the 10x budget, since each event costs about one true-event's bytes. It is not an independent metric and should not be discussed as if it were.

**Mechanism logic.** "Exogeneity is necessary but not sufficient" (Section V, X81) is contradicted by Table II. The call-masked start depends on page j's samples, so by the paper's own definition it is endogenous, yet it recovers the loss (+0.02 / -0.00). What the evidence supports is "excluding the page's events from the start is what matters; an exogenous start is one label-free way to do that".

The self-censored start (X97) was null by construction, and the authors' post-run note says so: censoring at the detection knob alters only pages where something already crossed k. The registered test therefore says nothing about the CFAR remedy. Only the censor-at-3 variant (+0.05) is informative.

## 3. Experimental support per main claim

| Claim | Support | Assessment |
|---|---|---|
| Page-local loses recall on flight calls | X55, X62, X98 (registered); X99/X99b (converged reference, extended grid); X91 chance; X66 mask control | **Strong on this night.** My re-analysis of X98 gives page-local minus reference of -0.137 / -0.150 / -0.165 / -0.191 / -0.216 / -0.157 at 2/3/5/10/20/40x, 6/6 units at every budget. One night, six units. |
| Loss replicates on independent data | X100 NBM: -0.073 (-0.088 to -0.057), 6/6 folds; HARP/SoundTrap descriptive -0.075; pooled exploratory -0.054 | **Moderate.** The NBM folds are random file partitions, so the CI ignores recordist/site clustering. The clips are curated and dense (about 4 labelled calls per trial), not night archives. The NBM loss shrinks with budget (-0.113 at 3x, -0.104 at 5x, -0.073 at 10x, -0.036 at 20x). At T_s >= P the loss is larger (-0.117 to -0.122 at T_b = 32), so the headline understates it there. |
| Cause: the page's events contaminate the start | X66 (call mask vs random mask, +0.127), X81 surrogate, threshold inflation 10 % at calls | **Partial.** The mask control is energy-defined and cannot separate calls from co-located energy (conceded). The median start fails as much as the mean (unexplained, and inconsistent with sparse contamination). The call-share figure is unreliable (Section 2). X97 is uninformative. |
| Exogenous starts recover the loss | X98: sketch -0.020, L = 1 -0.017, L = 2 +0.026, j-1 statistics -0.015; X100: all within 0.01 | **Supported at the selected structures. The NBM support is vacuous for lookback** (T_s = 512, so lookback = reference by construction). At NBM T_s = 2,048 and 8,192 (T_b = 32) the sketch and page j-2 starts lose 0.055-0.059 (6/6 folds) and lookback L = 2 loses 0.018-0.032. |
| Lookback approaches the reference as L grows (-0.032, +0.016, -0.007, +0.003) | X99b L sweep | **Confounded.** G1/G2 select T_s = 32,768, G4/G8 select 8,192. At the reference's fixed structure (T_b = 32, T_s = 8,192) the sweep is -0.032, +0.001, +0.002, +0.003: clean, and L = 2 does not exceed the reference. That is the result to report. |
| Two pages of lookback recall more than the sketch (+0.045) | X98 Q2 (registered) | **Supported at 10x and at fixed structure** (-0.042 at T_b = 32, T_s = 8,192, 6/6). The size depends on budget (Sa - G2: -0.012, -0.007, -0.022, -0.031, -0.045, -0.031, -0.024, -0.008 at 2, 3, 5, 7, 10, 15, 20, 40x): 10x is the peak. |
| "Sketch as good as lookback on independent recordings", hence sketch as the default | X100 at 10x | **Not supported.** It holds only at 10x, where T_s = 512. At 3x and 5x the sketch is 0.014 and 0.028 below lookback (5/6 folds) and the page j-2 start 0.029 and 0.032 below (6/6). At fixed T_s = 2,048 the sketch is 0.041 below lookback. The design guide's default is chosen on a null result from a condition where no start matters. |
| Converged warm-up is "exact in practice" and cheap | Observation 1 (design signals); X64 energy (design-signal W) | **Not shown for flight calls.** The flight-call reference selects T_s = 8,192, for which no convergence was observed within 32 pages. The warm-up was never an arm on flight calls. The conclusion's "a converged warm-up is exact" is an overstatement for the main data. |
| Recursive STA/LTA shows the same loss | X93 | **Loss supported (-0.35, wide CI). Recovery not:** L = 2 is -0.12 (-0.34 to +0.10), and page-local recall in one unit is 0.00. The datapath's STA/LTA lane has no demonstrated accuracy benefit from lookback. |
| Datapath bit-exact; speed and energy | X74, X84, X94, X96; X89/X90 | **Verification is solid within its scope** (the BirdVox pages were not run on the board). The energy claims are model and estimate, gated on unimplemented clock gating, and the paper says so. |

## 4. Major issues (most severe first)

**M1. The start comparisons, the design guide and the NBM "replication" of lookback are confounded with the held-out time-constant choice.**

Every detector selects its own (T_b, T_s) on the other units. Differences between starts therefore mix the start with the structure each start happens to favour. Three consequences, all from the authors' curves:

- (a) **NBM.** At 10x the held-out selection picks T_s = 512 for lookback, sketch and page j-2 in every fold, and for the reference in 2/6 folds. With T_s = 512, (1-1/T_s)^{2P} = 3e-4: lookback L = 2 is the stateful detector to numerical precision. At fixed (T_b = 32, T_s = 512), G2 - D2p = -0.000 (-0.000 to +0.000), and at 20x the held-out difference is exactly 0. The registered "equivalence" N2 and the abstract's "two pages of lookback were equivalent to the reference within 0.05" are therefore true by construction and carry no evidential weight. The paper applies exactly this caveat to the 16-unit test ("Ts = 512 ... where the two starts nearly coincide by construction") but omits it here.
- (b) **NBM at T_s >= P**, the regime that motivates the paper (fixed structure, oracle threshold per fold, 10x):

  | (T_b, T_s) | page-local | sketch | page j-2 | L = 1 | L = 2 |
  |---|---|---|---|---|---|
  | (32, 2,048) | -0.117 | -0.059 | -0.059 | -0.028 | -0.018 |
  | (32, 8,192) | -0.122 | -0.056 | -0.055 | -0.036 | -0.032 |
  | (128, 8,192) | -0.072 | +0.010 | -0.002 | +0.022 | +0.008 |

  The sketch and page j-2 start lose 0.055-0.059 in 6/6 folds at T_b = 32. The abstract's "every such start lay within 0.01 of the reference" holds only for the T_s the selection lands on at one budget. Even under the held-out protocol, the sketch is 0.014 and 0.028 below lookback at 3x and 5x, and the page j-2 start 0.029 and 0.032 below (6/6 folds). So the design guide's basis ("on the independent recordings the sketch was as good as lookback ... so the sketch is the default") is a null result from the one condition where no start can differ.
- (c) **BirdVox, X99b.** Lookback L = 1/2 selects T_s = 32,768 (contraction 0.88), whereas L = 4/8 and the reference select 8,192. At the reference's structure the L sweep is monotone (-0.032, +0.001, +0.002, +0.003) and L = 2 equals the reference. The reported non-monotone sweep (+0.016 at L = 2) and lookback "exceeding" the reference are structure effects. At (T_b = 128, T_s = 32,768) lookback L = 2 reaches 0.410, above the reference's best structure (0.388). That points to a different phenomenon: at long T_s, a start that forgets events older than page j-2 beats a stateful scale inflated by preceding calls. This is the CFAR masking-by-earlier-targets effect that Section IV mentions in one sentence.

*Revision.* R1 says the host chooses the time constants at query time, so a start must be judged at every time constant the host may choose, not only at the one a selection favours.

- Report every start comparison per fixed structure (at least T_s in {512, 2,048, 8,192, 32,768}) and over the budget curve, on BirdVox and NBM, with the contraction factor (1-1/T_s)^{LP} next to each row.
- Re-state the NBM lookback result as "uninformative at the selected T_s = 512".
- Rewrite the design guide from the per-T_s results. On both data sets, at T_s >= P, lookback >= sketch, and the sketch is never measurably better. Make "the sketch is the default" conditional, or drop it.
- If a confirmatory statement is wanted, register a re-analysis of the existing X100 curves at fixed T_s >= P before looking further, or a fresh NBM draw with a T_s grid up to 32,768.

**M2. The objective, the reference and the operating regime limit what "loss" means.**

- (a) R6 defines correctness as decision equality with the stateful detector. All reported numbers are recall against annotations, and the abstract's comparisons are "fewer calls than the reference". Lookback L = 2 exceeds the reference in X55 (+0.05), X98 (+0.026), X99 (+0.028) and X99 at 20x (+0.044 in my re-analysis). In X98 it does so even at a fixed structure (+0.023 to +0.026; the X98 reference has only 16 warm-up pages at T_s = 8,192). A start that beats the "exact" answer is not converging to it. The paper needs to say which objective each claim serves. Report per-page decision agreement with the stateful detector (R6) separately from recall against truth (detection quality).
- (b) The stateful running mean is not a strong detector. Its long-memory scale is itself masked by preceding calls, as the (128, 32,768) result shows. Seismology's standard fix, freezing the LTA during triggers, which the paper cites as [26], is never evaluated as a reference or as a start. A frozen or censored stateful detector would show how much of the "page-local loss" is a gap to a reasonable detector and how much is a gap to one particular recursion.
- (c) The operating regime is weak:
  - At 10x, precision is fixed at about 0.03-0.06 by construction.
  - The reference misses about 60 % of calls.
  - In X91, page-local recall lies at or below the chance 95 % quantile in four of six units (01: 0.147 vs 0.206; 02: 0.300 vs 0.300; 05: 0.273 vs 0.364; 10: 0.134 vs 0.134).

  The loss is real, but it is measured where the detector is a candidate selector for a downstream classifier. State that use case explicitly and report the budget curve (Fig. 1 does this exploratorily; my re-analysis of X98 shows the loss is stable from 2x to 40x, which helps and should be in the paper). If possible, give one result with a second-stage classifier, or with a practical front end (PCEN, which the introduction invokes), to show that the conclusion survives outside a time-domain amplitude detector.

**M3. Mechanism statements are inconsistent with the authors' own controls and measurements.**

- (a) "Exogeneity is necessary" is contradicted by the call-masked start (endogenous by definition, recovers the loss).
- (b) "A single flight call fills about 0.06 of a page" comes from an extent estimator that returns one sample for 18 % of calls and measures only the -20 dB core. The true call duration, plus the +/-10 ms margin the mask itself uses (at least 0.23 of a page per call), places calls at a much larger page share.
- (c) This also bears on the open puzzle "we have no explanation for why a median start ... fails as much". A median of |y - m| is robust to sparse contamination, not to energy spread over a large share of the page. Longer true extents, or broadband energy around calls, would explain why the median fails while a mask that covers 20+ ms around each call succeeds.
- (d) X97 cannot test censoring as registered (null by construction).
- (e) "Threshold raised by a median of 10 % at the calls" is reported for page-local, masked and lookback starts but not for the median start or for pages without calls. That is the diagnostic that would discriminate between contamination and page-to-page threshold variance.

*Revision.*

- Re-measure call extents with an annotation- or spectrogram-based criterion and report the page share distribution.
- Report s0/s* (start scale over stateful scale) for the mean, median, masked, censored-at-3 and lookback starts, separately for pages with and without calls.
- Add a quantitative miss model: per call, predicted missed if the stateful detector's peak margin is below the page-local threshold inflation. Compare predicted with observed loss per unit. The paper has both ingredients (margins 1.06-1.37 on HARP, inflation 4-21 % on BirdVox), but on different data.
- Either register a censoring test below the detection level (iterated, at 2-3 sigma), or present X97 only as a design-time check.
- Delete "necessary".

**M4. Generality and over-statement.**

- The title ("Why Page-Level Normalization Fails") and parts of the abstract and conclusion generalise from one BirdVox night. The paper's own evidence shows no loss on seismic running means, gunshots, fin whale pulses and ABZ calls, a small loss on ECG, and -0.05 to -0.07 on independent bioacoustic data.
- The conclusion's "this cost recall in every registered test" is false as written: X52 (BirdVox, registered, 2x) was inconclusive.
- NBM folds are random file partitions. Recordings by the same recordist or site can sit in different folds, so the -0.088 to -0.057 interval is likely too narrow. Use recordist/site/session metadata for grouping if NBM provides it, or a file-cluster bootstrap. If neither is possible, say that the interval is conditional on file independence.
- The NBM clips are curated, labelled excerpts with dense calls. They are not the night-long, mostly empty archive of Section III. State this.

*Revision.* Rescope the title ("can fail", or "When page-level normalization fails"). Correct the conclusion. Give BirdVox and NBM effect sizes together, with their budget dependence.

**M5. The converged warm-up's exactness is not established on the main data, and this weakens the system argument.**

The paper's own account makes warm-up the natural exact solution ("exact and cheap per query"). Lookback's slots matter only "when reads are expensive or many short queries arrive", which is "argued, not measured". The exactness was observed on the design signals, not on flight calls, and not within 32 pages at T_s = 8,192, the reference's choice in every BirdVox unit. The warm-up energy (649.3 µJ) is a design-signal geometric mean. So the only start shown to be exact is unverified at the flight-call configuration.

The datapath's distinctive feature, staggered slots, serves lookback. The design guide makes the sketch the default, which needs no slots. The paper should resolve this coherence problem:

- Add a warm-up arm (W = 32, 64, 96) to a flight-call comparison and report decision agreement and recall.
- Measure or cite a query mix.
- After M1, state which start the evidence actually favours at T_s >= P, and how the datapath supports it.

**M6. Sequential, review-driven testing on the same recordings.**

The ledger lists about 45 registered tests and 15 smoke tests in about 72 hours. Several were amended after reviews (X100 N3/N4 added after the J13 exploratory finding). The operating point (10x) was fixed after an exploratory re-analysis on the same recordings. Registration is in a private repository. "Fresh segments" are fresh draws from the same ten hours per unit, which are temporally correlated in bird activity.

The paper discloses all of this, and that matters. But "registered" in the abstract suggests a level of protection the design does not give. It needs:

- a verifiable timestamp (a public hash on OSF or Zenodo);
- an explicit statement that BirdVox confirmatory tests protect only against segment overfitting;
- one pre-specified primary analysis on genuinely new data across a budget range and a T_s range, not at one budget.

## 5. Minor issues

1. Abstract: "recalled 0.191 fewer calls" should read "recall lower by 0.191 (absolute; 49 % of the reference's recall)".
2. Abstract and Section V: "lay within 0.01 of the reference" refers to point estimates whose CIs reach +/-0.035. Say so.
3. W inconsistency: "2 to more than 32" (abstract, Table II note) vs "4, 16, more than 32" (Section IV, Table III).
4. Table II mixes references across columns (events across pages vs page-scoped; 16-page vs other warm-ups). Split by reference or add a reference row per column.
5. The 17-value sketch is "filter-independent" only for linear FIR filters of at most 16 taps. Its scale assumes a Gaussian MAD/SD ratio (`sqrt(2/pi)*sqrt(var)` in x60.py), unlike the page-local start's empirical MAD. State both assumptions. On heavy-tailed backgrounds (the paper reports 2.5x on ECG for the recency sketch) the sketch start is biased.
6. Report the transferred-threshold result (metric b) for X98, the abstract's headline, as is done for X99 and X100.
7. Section IV "Checks": the margins 1.06-1.37 come from HARP units (X79), not flight calls. Do not juxtapose them with the flight-call sizing without saying so.
8. Give the BirdVox units' spacing. The paper calls them "co-located". If they hear the same birds, units are not independent and the six-unit t interval overstates the df.
9. The fixed-threshold baseline (one per-unit constant from the first 8 pages) is a straw man for R4. A block-adaptive fixed threshold, or an hourly noise estimate, would be a fairer non-recursive comparator.
10. Aligned 4-page block normalization (B4) reads later pages of its block. Put its read cost in Table III. At the reference's structure it lies -0.036 from the reference, about the same as L = 1.
11. X93 STA/LTA: page-local recall 0.00 in unit 01 and a CI of -0.56 to -0.13 indicate strong heterogeneity. Report per-unit values in the text, and do not cite STA/LTA as support for the lookback datapath.
12. Proposition 3 could move to the Supplement. It sizes a regime (rho >= 0.5 at T_s = 8,192) that no data set in the paper reaches, and it takes space from the mechanism analysis that M3 needs.
13. The prose is ledger-dense (many numbers per sentence, test IDs, nested parentheses). A Sensors J reader needs one results table per question and fewer inline intervals.
14. Data availability "will be released with the final version". Reviewers cannot check the private registration or the code. Provide an anonymised archive now.
15. Equivalence margins (0.05, 0.03, 0.02, 0.021) vary across tests without justification. Fix one margin with a rationale (for example, the smallest recall difference that changes a design decision).

## 6. Decision probabilities

Current manuscript:

| reject | major revision | minor revision | accept |
|---|---|---|---|
| 40 | 50 | 8 | 2 |

The page-local loss on BirdVox is convincing, and the transparency is exemplary. Even so, the paper's practical contribution (which exogenous start to use, and why) rests on comparisons whose headline numbers are produced by the time-constant selection. The independent replication of lookback is vacuous at T_s = 512. Some mechanism statements contradict the paper's own controls. A careful reviewer who re-runs the curves per structure, as I did, will find M1 quickly.

If M1-M3 were resolved (per-structure and per-budget start comparisons with a rewritten design guide; separate R6 agreement and recall, plus a frozen/censored stateful reference; corrected mechanism claims with measured call extents and a quantitative miss model):

| reject | major revision | minor revision | accept |
|---|---|---|---|
| 12 | 43 | 37 | 8 |

## 7. Single most valuable change

Report every start comparison (page-local, sketch, page j-1/j-2 statistics, lookback L = 1, 2, 4, 8, converged warm-up) at **fixed time constants spanning T_s = 512 to 32,768 and across the budget curve**, on both BirdVox and NBM. Put the contraction factor (1-1/T_s)^{LP} beside each row, and rebuild the design guide from that table.

Under R1 the host can choose any T_s, so this table, not the held-out-selected single number, is the relevant evidence. The authors' own curves already show what it changes:

- On NBM, the "every start within 0.01" result is an artefact of T_s = 512. At T_s >= P the sketch loses 0.055-0.059 and lookback 0.018-0.032.
- On BirdVox, lookback's apparent overshoot of the reference and its non-monotone L sweep disappear at the reference's structure.

The paper's recommendation and the justification for the state-slot hardware both depend on getting this table right.
