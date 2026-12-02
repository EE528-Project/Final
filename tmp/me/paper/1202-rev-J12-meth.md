# Review J12 (methodology): "Adaptive Event Detection on Archived Flash Pages: Why Page-Level Normalization Fails, Three Exogenous Starts, and a Read-Path Datapath" (IEEE Sensors Journal)

Reviewer focus: signal detection (CFAR, adaptive thresholds, STA/LTA, recursive estimators), bioacoustic event detection, experimental methodology and statistics.

Material read: main_sensj.pdf/.tex (10 pp.), supplement.pdf (ledger), SPEC/experiments.md (X55, X60, X62, X66, X81, X82, X91, X93, X97, X98 rules), results/*.md for those tests, host/exp2/{r1,x98,core,dets}.py. Re-analysed results/X98_curves.csv.gz, X55_birdvox_curves.csv.gz and X62_birdvox_curves.csv.gz (selected structures per fold; recall at 10x by time constant). No file was modified.

---

## 1. Summary

The paper studies a recursive adaptive detector (EMA baseline b, EMA mean-absolute-deviation scale s, threshold k*C*s; plus a recursive STA/LTA variant) run on the flash read path of an archiving sensor node, where the detector configuration is chosen at query time (R1), a page's answer must not depend on the query (R2), and extra reads cost energy (R3). The central claim is that page-level normalization (restarting the recursion on each 4 KB page from that page's own mean and MAD) loses recall because the page's own events inflate the start scale ("endogenous" start, the read-path analogue of CA-CFAR target masking). Three "exogenous" starts are compared: a stored 17-value write-time sketch of page j-1, a converged warm-up of W pages, and bounded lookback over L pages. The main evidence is on BirdVox-full-night (one night, six co-located units): a registered test (X98) on 1,800 fresh segments with recall read at exactly 10x the true-event bytes gives page-local -0.191 (-0.248 to -0.135) against a page-scoped stateful reference, lookback L=2 +0.026 (-0.006 to +0.057), and L=2 better than the sketch by 0.045 (0.012 to 0.078). Two earlier registered tests, a chance baseline, call-mask controls, a self-censored start and a recursive STA/LTA test are offered as support. A short analysis section gives a window observation, a contraction bound for lookback (Prop. 2) and a self-masking proposition (Prop. 3). An RV32IM-SoC datapath with three staggered state slots is verified bit-exact in RTL and on an FPGA with a flash emulator, with sky130 post-layout estimates; energy is argued to limit every design to about one full rescan per day.

The work is unusually candid about its limits and the replicated page-local loss on BirdVox is real in the sense that three disjoint segment draws give the same sign in (almost) every unit. The cleanest piece of evidence, which the paper underplays, is that a start from the *previous* page's statistics (same estimator, same per-page restart, same recursion) recovers almost all of the loss (X98: -0.015), as does a start from the *next* page (X81). That isolates "the page's own content in the start" from "restarting per page".

However, my re-analysis of the X98 curves shows that (i) every detector selects the largest time constant on the grid (Ts = 8,192 in 41 of 42 held-out folds) and recall rises monotonically with Ts for every non-page-local detector, so the operating point sits on the grid boundary; (ii) at that Ts the paper's own convergence results (Prop. 2: contraction e^{-LP/Ts} = 0.61 for L=2; Obs. 1: warm-up needs > 32 pages) say that neither lookback nor the 16-page-warm-up reference is near the whole-log state, yet L=2 beats the reference in all three samples; (iii) the "held-out" knob is in fact set on the held-out unit's own curve (only the structure is held out, and the structure never varies). Together with the near-chance operating regime, the single night, and missing cost-matched within-page competitors, the experiments support "on these BirdVox recordings, at this operating point, own-page starts lose recall against starts that exclude the page" but not the general claim in the title, and not the framing that lookback succeeds because it approximates the stateful answer.

---

## 2. Correctness of the analysis

**Detector and definitions.** Eq. (1) and the decision rule are standard. C = sqrt(pi/2) (tex line 107) is correct for converting a Gaussian mean absolute deviation into a standard deviation.

**Observation 1 (window).** Correct and essentially definitional: a function of a bounded window cannot equal an IIR recursion's output for every input. It adds little; the useful part is the empirical statement that Q.16 decisions coalesce after W pages (4 / 16 / > 32 pages for Ts = 512 / 2,048 / 8,192). Note the consequence the paper does not draw: at the time constant the held-out selection actually picks on flight calls (Ts = 8,192), convergence was not observed within 32 pages, and it was observed only on the design signals, not on flight calls. The X98 reference has 16 warm-up pages from a cold start (state initialised from the first 128-sample block, dets.py `d2_running`), so at Ts = 8,192 it is itself a long lookback, not the whole-log answer that R6 defines.

**Proposition 2 (lookback converges).** I checked the derivation. e_b(n) = (1-1/Tb)^n e_b(0) holds because the baseline recursion is linear. With | |y-b| - |y-b*| | <= |e_b|, summing the geometric series gives |e_s(n)| <= (1-1/Ts)^n [ |e_s(0)| + Tb/(Ts-Tb) |e_b(0)| ] for Tb < Ts, i.e. Eq. (2) is correct (the factor (1-1/Tb) is dropped, which is conservative). The Tb >= Ts remark is a valid but loose upper bound. The decision-perturbation condition is correct. Two problems: (a) the bound gives a *state* error, not a recall difference; the paper acknowledges this. (b) At the selected Ts = 8,192 with P = 2,048 the contraction for L = 2 is e^{-0.5} = 0.61, for L = 1 0.78. Proposition 2 therefore does not explain why L = 2 recovers the loss on flight calls; the explanation must be that the start excludes page j's events (exogeneity), which is what X81 and the previous-page start show. The proposition is correct but is not the mechanism behind the main result.

**Proposition 3 (arbitrarily strong events).** The chain s_n >= (1-1/Ts)^n s_0, s_0 >= rho*kappa*A - O(sigma_w), (y-b) <= (1+beta)A, hence (y-b)/(C s) <= (1+beta)/(C rho kappa (1-1/Ts)^n) as A -> infinity, is correct for a zero-mean event (so the page mean is not shifted to first order). The numerical claims check out: with k = 3, kC*kappa = 2.27; at Ts = 2,048 the maximum of 2.27*rho*exp(-rho) is 0.84 < 1 (never satisfied); at Ts = 8,192, 2.27*0.51*exp(-0.1275) = 1.02 (satisfied from rho ~ 0.51). But the regime requires events filling more than half a page with very long Ts, whereas flight calls fill ~0.06 of a page. It is the textbook CA-CFAR self-masking result specialised to an EMA, it does not describe the observed losses (the paper says so), and its STA/LTA analogue failed its registered prediction (X93: 0 of 12; the kappa-free form was found post hoc). I recommend moving Props. 1-3 to the supplement and replacing them with a finite-strength analysis: the expected start-scale inflation on a page with a call, E[s_0 | call] / E[s_0 | no call] ~ 1 + rho*(kappa*A/(sigma_w*sqrt(2/pi)) - 1), and the resulting recall loss *at a matched alarm count*. Only the call-correlated part of the inflation can cost recall once bytes are matched, because a uniform scale bias is absorbed by the knob. That is the quantity the experiments actually measure, and the paper's own 10 % median threshold rise at calls (IQR 4-21 %) is its empirical counterpart.

**"Robust statistics gain nothing" (Section V).** The conclusion may be right, but the stated reason is not. The paper argues that the background is close to Gaussian (mean/1.18 MAD = 1.00), so robust statistics do not help. Robust estimators are supposed to bound the influence of *outliers*, here the calls, whatever the shape of the background. The real reason is that the contaminants are weak (near-threshold calls; missed calls peak at 1.06-1.37 times the threshold on the independent units). At contamination epsilon ~ 0.06 the median-based scale moves almost as much as the mean-based one: if 6 % of the samples lie above the median of |N(0,1)|, the median of |y| moves from the 0.5 to the 0.532 quantile of |N|, i.e. +7.6 %. That is the same order as the observed 10 %. Bounded influence does not help when the contaminants are not outliers. The paper should say this. The mean/MAD ratio is also a weak test of Gaussianity; use kurtosis or a QQ summary.

**Matched-bytes metric (code check).** `nbytes` = 8 B per event + 2 B x the union of 128-sample windows around events, and `ideal_bytes` applies the same formula to the call times. "Bytes" is therefore almost exactly the *number of alarms* (264 B each, minus overlaps), and "10x the true-event bytes" means about ten alarms per annotated call. Precision is then capped near recall/10 by construction. The stated 0.03-0.06 precision is a consequence of the operating point, not only "as expected for an amplitude detector on tonal calls". The paper should state plainly that the primary metric is recall at a fixed alarm count of about 10 per true call, and that setting this count needs the true number of calls (an oracle quantity).

**Held-out selection (code check, host/exp2/r1.py `interp_held_out`, used by X98).** For each left-out unit, the structure (Tb, Ts) is chosen on the other five units. The recall reported for the left-out unit is then read on *that unit's own* upper recall-vs-bytes envelope (a running maximum over all knob points with bytes <= R, linearly interpolated, anchored at (0,0)). So the knob is effectively set on the test unit to hit exactly 10x its own true-event bytes. Only the structure is held out, and in X98 the structure is the same in 41 of 42 folds (see 3.1), so in practice nothing is held out. The text says otherwise: Section V says "interpolates the knob, still on the other units", the Fig. 1 caption says "structure and knob chosen on the other units", and Table II says "knob interpolated on the other units". These descriptions do not match the code. For a matched-operating-point comparison an oracle knob is acceptable, since it treats all detectors alike and is the analogue of comparing at fixed Pfa. It must be described as such, and it must not be called held-out recall. The running maximum over knobs also lets a detector with non-monotone bytes(k) pick the best of several knobs on test data. Low k merges long runs into few events, so bytes are non-monotone in k, e.g. X98 unit 01, D2 at k = 1.0: only 209 events. Interpolating between knob points corresponds to randomising between two thresholds, not to a single realisable knob.

---

## 3. Experimental support per main claim

### 3.1 Claim A: page-level normalization loses recall on flight calls (X98, with X55, X62)

- **Data:** one BirdVox-full-night night, six units the paper itself calls co-located; 64-page segments (5.5 s); X98 has 64-304 scored calls per unit (unit 01: 64 calls, binomial SE of recall ~0.05). X55 had only 22-67 calls per unit (252 in total).
- **Independence:** segments are disjoint across draws (verified in x98.py `unit_trials`). The unit of inference is the recorder (n = 6). Co-located units recording the same migration on the same night are not independent replicates of deployments, so the inference extends to "this night at these sites". "Fresh segments" protect only against segment-level overfitting, which the paper states.
- **Pre-registration:** the X98 rule (SPEC/experiments.md, commit 5066136) fixes data, detectors, metric and Q1-Q3 before running, and the run matches it. But the budget (10x) was chosen after an exploratory re-analysis of the X52 curves, the reference was switched to the page-scoped variant after X55's control failed, and X98 was designed after seeing X55/X62/X81. The registered prediction for Q2 (|Sa - G2| < 0.03) failed (observed 0.045), which the paper does not say.
- **Statistics:** 95 % t over six unit differences, exact sign-flip p. Q1 has all six units negative (p = 2/64 = 0.031), and the effect is replicated in three disjoint draws (-0.187, -0.125, -0.191). For the BirdVox night this is the paper's most solid result.
- **Matched bytes:** matched by an oracle knob on the test unit (Section 2). Legitimate for the comparison if described correctly.
- **Controls:** the previous-page start Sk (-0.015) and the next-page start in X81 are the decisive controls: same restart mechanics, same estimator, only the page whose samples form the start differs. The paper lists Sk as an "oracle" in Table II and never names it as the key contrast.
- **Chance baseline (X91):** stateful detection is 3.8x chance precision, page-local 1.9x. Per unit, page-local recall lies at or below the 95 % chance quantile in 01 (0.147 vs 0.206), 02 (0.300 vs 0.300), 05 (0.273 vs 0.364) and 10 (0.134 vs 0.134), i.e. in four of six units. The loss is therefore a contrast between a weak detector (recall ~0.4 at ~10 alarms per call) and one that is near chance in most units.
- **Operating point on the grid boundary (my re-analysis of X98_curves.csv.gz):** every detector picks Ts = 8,192 in every fold except page-local on unit 10 (41/42). Mean recall at 10x by Ts:

  | Ts | D2p (ref) | page-local | sketch Sa | L=1 | L=2 |
  |---|---|---|---|---|---|
  | 512 | 0.198 | 0.167 | 0.205 | 0.197 | 0.198 |
  | 2,048 | 0.342 | 0.198 | 0.322 | 0.323 | 0.339 |
  | 8,192 | 0.391 | 0.203 | 0.374 | 0.380 | 0.417 |

  (Tb = 32; Tb = 128 and 512 give the same pattern. X55 and X62 show the same monotone rise with Ts and a flat page-local.) The optimum may lie at Ts > 8,192, or at a non-adaptive threshold estimated over many pages. If so, (a) requirement R4 ("a fixed threshold fails", which motivates adaptation) is not supported on this data set; (b) the page-local loss at Ts = 512 is only -0.03, so the size of the effect is a property of the long time constant the data prefer; (c) a stored slow noise-floor estimate could be the obvious solution. The Ts grid must be extended (16,384, 32,768, 65,536) and a non-adaptive baseline added before the size of the loss and the ranking of starts can be trusted.
- **Generalization:** the independent-data test (X75) was not judged (7 of 16 units feasible). It shows -0.075 (-0.154 to +0.004) descriptively, and pooled post hoc over 20 units -0.054, about a quarter of the BirdVox effect. Right whale: not evaluable; Antarctic blue whale: inconclusive; seismic running mean: no loss; gunshots: no loss. The page-length test (X56) shows the loss falls to -0.02 at 341 ms pages (8,192 samples, i.e. a 16 KB NAND page at this sample rate). The effect is thus specific to short pages relative to the selected Ts, and the title's "Why Page-Level Normalization Fails" generalises beyond what is supported.

Verdict on Claim A: supported for one night, one detector family, 4 KB pages at 24 kHz, at an operating point near chance and at the edge of the parameter grid. Not supported as a general statement.

### 3.2 Claim B: the cause is the page's own events in the start (X60, X66, X81, X82, X97)

- **Previous-page and next-page starts recover the loss** (X98 Sk -0.015; X81 H-B). This is good evidence for "own-page content", and the clearest result in the paper.
- **Call mask.** Against the D2 reference the oracle mask "recovers the loss in point estimate (+0.02)". Against the page-scoped reference, which the paper adopts for X98 and Fig. 1 because it is the like-for-like one, the oracle mask leaves -0.04 / -0.06 (Table II, interpolated column; X66: M - D2p = -0.059, -0.121 to +0.003). The reference is chosen per claim, and under the reference the paper itself calls primary, roughly a quarter of the loss is not explained by masking the annotated calls.
- **The random mask control is confounded with energy** (acknowledged). The K2 margin "has no effect" passed at +0.026 (+0.004 to +0.047), so the CI excludes zero. Outside BirdVox the same check failed (X82: -0.080). X81's surrogate was not matched in error size on call pages (acknowledged). The selective-shift test SM6 failed (acknowledged).
- **The call extent behind the mask is questionable.** It is energy-defined: median 5 ms, IQR 2-18 ms (X60_mechanism_starts.md). That is short compared with the durations usually reported for nocturnal passerine flight calls (tens of ms and longer). It suggests that most annotated calls are barely above the 5 ms RMS floor, which fits the near-chance operating regime. The "0.06 of a page" share used to dismiss Prop. 3, and the coverage of the oracle mask, both rest on this measure. Validate it against a spectrogram-based or manual extent on a subset.
- **Self-censoring (X97)** at the detection knob changes nothing by construction, as the authors explain; as registered, it is a strawman. A fair CFAR comparison is a censoring sweep below k (e.g. 1.5, 2, 2.5), plus order-statistic or low-quantile block estimators (e.g. the 25th percentile of the 16 block MADs, or minimum statistics as used for audio noise-floor tracking). Censoring at 3 already recovers 0.05, and dropping the top 2-4 of 16 blocks recovers 0.04-0.05, so the trend has not been followed to its end.

Verdict on Claim B: "starts that exclude page j are about as good as the reference, starts that include it are not" is well supported. "The annotated calls are the cause" is only partly supported: under the primary reference a residual remains, the controls are energy-confounded, and the within-page remedies tested are not the strongest available.

### 3.3 Claim C: lookback L=2 beats the sketch and is close to the reference (X98 Q2, Q3)

- Q2: L=2 - Sa = +0.045 (0.012 to 0.078), all six units. Q3: L=2 - D2p = +0.026, equivalence not shown.
- **L=2 lies above the reference in all three samples** (X55 +0.046, X62 +0.040, X98 +0.026; L=2 >= D2p in 5 of 6 X98 units). **L=2 also beats L=1 in all six X98 units** (by 0.015-0.066), and in X56 at P = 1,024 L=2 is +0.072 while L=1 is -0.065. Recall is non-monotone in L, and the reference is not an upper bound. Under the paper's own framework (R6: the target is the whole-log decision; Prop. 2: lookback converges to it as L grows), lookback should approach the reference from below as L grows, not overshoot it at L = 2 and stay there. X81 shows that exogenous starts miss 16-32 % of the calls the reference finds while matching or beating it in recall, so their decisions disagree with the reference substantially even though their recall does not. "Lookback beats the sketch" is therefore not evidence that lookback better approximates the stateful answer. It shows that a different detector (restart from page j-2's statistics, two pages of recursion) happens to score better on these data, for reasons the paper does not explain.
- Required: an L sweep (0, 1, 2, 3, 4, 8, 16, plus a long warm-up as a proper whole-log reference with W >= 64 pages at Ts = 8,192), and the per-page decision agreement with the whole-log detector on BirdVox (R6 is measured only on the design signals: 15.3 % / 71.8 %).
- The sketch was evaluated with a different selected Tb (128) than L=2 (32). Report the comparison at a common structure as well.
- **STA/LTA (X93)** uses the X55 segments only (not fresh), and L=2 leaves -0.122 (-0.342 to +0.099). The design-guide claim that lookback is near the stateful answer does not carry over to the second detector.

Verdict on Claim C: Q2 is a valid registered result on this night, but its interpretation in the paper (lookback ~ reference, determinism by construction) does not follow from the data.

### 3.4 Claim D: converged warm-up is "exact in practice" and cheap

Exactness was observed only on the design signals, and not within 32 pages at Ts = 8,192, the time constant the flight-call selection always chooses. It was never an arm of X98. The claim should be restricted to what was observed, or tested on BirdVox at the selected Ts.

### 3.5 Claim E: hardware (bit-exactness, speed, energy)

Bit-exactness is well verified (284/284 board runs, 74/74 STA/LTA trials, 4,678/4,678 one-page-equals-whole pages). The 5-11x speed claim is against a static *lower bound* on Cortex-M4 time, so it is conservative in direction, but the M4 was not measured. The range pairs the M4's extremes with the datapath's opposite extremes (6.7/1.4 = 4.8, 10.3/0.9 = 11.4), so state the like-for-like pairs. The energy-parity claim depends on clock gating that is not implemented (ungated, 9.7-24.6 µJ/page versus the M4 bound's 9.5-14.7 µJ). Pipelined page transfer is assumed but not shown, and the BirdVox pages were not run on the board. These limits are all stated; I raise no further methodological objection here.

---

## 4. Major issues (most severe first)

**M1. The operating point sits on the boundary of the parameter grid, and the reference is not the target the paper defines.** In X98, 41 of 42 held-out selections choose Ts = 8,192, the largest value tried, and recall rises monotonically with Ts for every non-page-local detector (0.20 -> 0.34 -> 0.39 for the reference). At that Ts: the 16-page-warm-up reference has not converged by the paper's own Observation 1 (> 32 pages); Prop. 2's contraction for L=2 is only 0.61; and L=2 exceeds the reference in all three samples, with recall non-monotone in L. The headline numbers (-0.191, +0.026, +0.045) therefore depend on a truncated grid and on a reference that is neither the whole-log answer (R6) nor an upper bound.
*Revision:* extend Ts to at least 32,768 (and 65,536), and add a non-adaptive or segment-level threshold baseline. Add a long-warm-up reference (W >= 64 pages at the selected Ts, so that Obs. 1's coalescence actually holds), and an L sweep up to 16. Report per-page decision agreement with that reference on BirdVox. Re-run Q1-Q3 on a fresh draw with the extended grid, registered in advance. If the optimum is a non-adaptive or very slow threshold, reframe R4 and add a stored slow noise-floor estimate as an exogenous start.

**M2. The near-chance operating regime and the oracle byte-matching are misdescribed.** The primary metric is recall at about 10 alarms per annotated call. Setting this count needs the true call count, the knob is set on the test unit's own curve, and only the structure, which never varies, is held out. The text, Fig. 1 caption and Table II footnote say the knob was chosen on the other units. Page-local recall lies at or below the 95 % chance quantile in four of six units (X91), and precision is capped near recall/10 by the choice of operating point.
*Revision:* describe the metric correctly ("recall at a matched alarm count, threshold set per unit"). Add (a) full recall-vs-alarm-count (or PR) curves with unit-level CIs, (b) recall at a fixed false-alarm rate per hour with the threshold transferred from the other units (a deployable protocol), and (c) a threshold-free summary such as partial AUC over 2-20x. State in the abstract that all detectors operate at low recall and precision and that page-local detection is near chance on most units.

**M3. One night, six co-located units: the generalization claim in the title and abstract is not supported.** All registered evidence for the loss comes from the same six recordings. The independent test was not judged (7/16 feasible); the pooled independent estimate, post hoc, is a quarter of the BirdVox effect; the seismic running mean, gunshots and fin whales show no loss; and the loss falls to -0.02 at 341 ms pages (X56).
*Revision:* either run a judged registered test on independent nights or sites where the detector is feasible (e.g. other BirdVox-style flight-call nights, or a recorder set chosen *before* looking at losses), or retitle and rescope ("can fail on short pages"; "on one night of flight-call recordings") and move the general framing to the discussion. State in the abstract that the effect depends on page length relative to the time constant.

**M4. Cost-matched within-page and block competitors are missing, so "within-page remedies fail" rests on weak alternatives.** The registered self-censored start censors at the detection knob and is therefore identical to page-local by construction. Censoring at 3 already recovers 0.05, and dropping 2-4 top-energy blocks recovers 0.04-0.05, but lower censoring thresholds, low-quantile or minimum-statistics block estimators, and OS-CFAR were not tried. Most importantly, *aligned multi-page block normalization* is missing: statistics over a fixed aligned block of 2-4 pages. It is query-independent by construction (R2), costs at most 1-3 extra reads like L = 1-3, and X56 suggests it would remove most of the loss (-0.02 at 4x page length).
*Revision:* add a censoring-threshold sweep (1.5-3), a 25th-percentile block-MAD start, a minimum-statistics start, and aligned 2- and 4-page block normalization as arms of the next registered test, all at matched alarm count.

**M5. The reference is chosen per claim, and the mechanism evidence is weaker under the primary reference.** The oracle call mask is reported as recovering the loss "+0.02" against the D2 reference. Against the page-scoped reference that X98 and Fig. 1 adopt, it leaves -0.04 / -0.06 (X66: -0.059, CI to +0.003). Event scoping itself matters: at Ts = 512, closing events at page ends costs 0.09 recall (X98: D2 0.287 vs D2p 0.198), the same order as the effects under study.
*Revision:* use one reference throughout (the page-scoped one, as argued), and restate the mask result under it ("masking the annotated calls recovers about three quarters of the loss"). Report a sensitivity analysis of the event rule (run-to-event, 50 ms merge, page scoping). Validate the 5 ms energy-defined call extent against spectrogram or manual extents.

**M6. Sequential adaptive testing, unverifiable registration and no power analysis.** The ledger lists about 40 registered tests and 15 smoke tests written and run within about 44 hours (11-30 15:30 to 12-02 11:0x). Each rule was written after the previous result: the budget was fixed after an exploratory re-analysis, and the reference was switched after a failed control. Rules sit in a private repository. No multiplicity correction is applied. The equivalence margin of 0.05 was kept although the six-unit half-width is about 0.06, so the equivalence tests could not pass. X81 tests over calls (bootstrap p = 0.0000) while all other tests use units.
*Revision:* release the full, unaltered git history (or a timestamped archive such as Zenodo/OSF) so that the commit hashes in the Supplement can be verified. Report the total number of analyses run on BirdVox. Run a power analysis before any further equivalence test, with an achievable margin or more units. Analyse all tests at the unit level. Label everything other than Q1 as exploratory or secondary in the main text, not only in the ledger.

**M7. The analysis section does not explain the observed effect.** Obs. 1 is definitional. Prop. 3's regime (rho >= 0.51 at Ts = 8,192) is irrelevant to calls occupying about 6 % of a page, and its STA/LTA prediction failed. Prop. 2 gives little contraction at the selected Ts. The "robust statistics gain nothing because the background is Gaussian" rationale is incorrect (Section 2).
*Revision:* move Props. 1-3 to the supplement and replace them with a finite-strength, matched-alarm-count analysis of call-correlated start inflation (Section 2). Correct the robust-statistics argument.

---

## 5. Minor issues

1. Abstract: 269 words with inline CIs; check the journal's length limit and remove the list of supporting tests, which reads as a ledger.
2. Table II mixes references across columns ("Registered" vs D2; interpolated and X98 vs D2p). Make one reference per table, or label every column header with its reference.
3. Fig. 1: the y-axis runs to 1.5 for a recall (the legend occupies the space); there are no CIs; the curves overlap; the figure shows the two earlier samples but not X98, the paper's primary test. Plot X98 with unit-level bands.
4. "Precision ... as expected for an amplitude detector on tonal calls": precision is also capped by the 10x operating point; say so.
5. The 15.3 % / 71.8 % page-disagreement figures in the Introduction are "at one configuration of each" without saying which; give the configuration and a range over the grid.
6. Self-censoring: report the selected k per unit so readers can see where "censoring at 3, below the selected knobs" lies.
7. X98's pre-registered prediction for Q2 (|difference| < 0.03) failed; report it, as other failed predictions are reported.
8. Section V: "lower in all six units, sign-flip p = 0.031, the smallest possible with six units": state that it is two-sided (2/64).
9. Sketch vs lookback comparison: the selected Tb differs (128 vs 32); add the comparison at a common structure.
10. The "co-located" units: give inter-unit distances and whether calls are shared across units, since this bears on n = 6.
11. The chance baseline ignores merging and clustering (stated in results/X91 but not in the paper); state it.
12. Section III quotes X98 numbers ("0.200 ... 0.391 ... 0.417") before the detectors and metric are defined.
13. The speed-up range pairs opposite extremes; give like-for-like pairs (same flash clock, same M4 variant).
14. "Converged warm-up ... exact in practice": add "on the design signals, for Ts <= 2,048" wherever it appears (abstract, Section VI, Conclusion).
15. Data availability: the reviewers have no access now; provide anonymised trial lists and scripts during review.
16. The X81 conditional-miss metric at a fixed configuration (page-local misses 0.775 of the reference's calls) is not matched in bytes and inflates the apparent effect; label it clearly as fixed-threshold.
17. Section VIII's design-signal result (1.20, 0.98-1.48) has a CI that includes 1; avoid "needs 1.20 times the bytes" without that qualifier.

---

## 6. Decision probabilities

If submitted now:

| reject | major revision | minor revision | accept |
|---|---|---|---|
| 35 | 50 | 13 | 2 |

The rigor and candour will earn a major revision from many reviewers. A reviewer who finds the grid-boundary selection, the oracle knob described as held out, or the near-chance regime will lean towards reject, as will one who reads the title against the single-night evidence. The density (ledger-style prose, mixed references) also costs goodwill.

If the top three major issues (M1-M3) were resolved, i.e. extended Ts grid with a non-adaptive baseline and a converged reference, correct metric description with transferred-threshold and PR results, and a judged independent-data test or rescoped title:

| reject | major revision | minor revision | accept |
|---|---|---|---|
| 12 | 38 | 43 | 7 |

---

## 7. Single most valuable change

Re-run the matched-bytes test once more on fresh segments with (a) the Ts grid extended past 8,192 plus a non-adaptive threshold, (b) a properly converged whole-log reference (W >= 64 pages) together with an L sweep up to 16, and (c) aligned 2- and 4-page block normalization as a cost-matched competitor, registered in advance with one reference and the metric described as recall at a matched alarm count. This one experiment settles whether the effect survives at the true optimum and whether lookback works because it approximates the stateful answer or for some other reason. It also settles whether a cheaper query-independent fix exists. Every headline number currently depends on these three points.
