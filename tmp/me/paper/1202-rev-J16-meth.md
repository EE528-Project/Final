# Review J16 (methodology / statistics), IEEE Sensors Journal

Manuscript: "Adaptive Event Detection on Archived Flash Pages: Why Page-Level Normalization Fails, Three Exogenous Starts, and a Read-Path Datapath" (main_sensj.pdf, 10 pp.) + Supplement (ledger of registered tests, Proposition 3).
Material checked: manuscript, supplement, SPEC/experiments.md (X98-X100c rules), SPEC/CHANGELOG.md, results/ (X55, X60 extents, X62, X66, X81, X82 + regbox, X91, X93, X97, X98, X98c, X99, X99b, X100, X100b, X100c), host/exp2 (core.py, r1.py, x52.py, x60.py, x98.py, x100.py). Re-analyses of curves are marked [re-analysis].

## 1. Summary

The paper asks how a recursive adaptive detector (running-mean baseline b and mean-absolute-deviation scale s with power-of-two time constants Tb, Ts; event while y - b > k C s) should be started on 4 KB flash pages (P = 2,048 samples, 85 ms at 24 kHz) when the configuration is chosen at query time. It argues that page-level normalization (start from the page's own mean and MAD) is "endogenous" and loses recall. It compares three "exogenous" starts (stored 17-value sketch of page j-1, converged warm-up, lookback over L pages) and presents an RV32IM SoC datapath (FPGA-verified, sky130 post-layout estimates) supporting all of them.

Main evidence: on BirdVox-full-night (one night, six units), a registered test on 1,800 fresh 64-page segments at a byte budget of 10x the true-event bytes gives page-local recall 0.200 vs 0.391 for a page-scoped stateful reference (-0.191, 95 % t -0.248 to -0.135, 6/6 units). On NBM European migration recordings (295 files, six random file folds) the loss is -0.073 (-0.088 to -0.057). Exogenous starts close most of the gap. Lookback L = 2 beats the sketch by 0.045 on BirdVox; on NBM the order depends on (Tb, Ts). The datapath is bit-exact in RTL and on the board. Against a static bound for an optimized Cortex-M4 it scans 4.8-11x faster, at similar energy only if clock gating were implemented.

The authors have been unusually transparent. The ledger, inconclusive and failed tests, and a long limitations section are all reported, and most numbers I traced match the result files exactly. The headline loss on BirdVox is robust within that night. It survives matched bytes, a transferred threshold, budgets 3-20x, every structure with Ts >= 2,048, a converged reference and an extended Ts grid.

The weaknesses are in what the evidence means. (i) The "why" in the title is not established, and one of its premises (calls fill about 0.06 of a page) rests on a broken extent estimator. (ii) Generality rests on one night of a near-chance detector, plus one independent data set, where all detectors selected the fast structure. (iii) The sketch-vs-lookback design guidance is confounded by which earlier page supplies the statistics. (iv) The accuracy problem and the accelerator address largely different query regimes.

## 2. Correctness of the analysis

2.1 Proposition 2 (lookback converges) is correct. Notation: e_b(n) = b_n - b*_n and e_s(n) = s_n - s*_n are the differences between the started detector and the stateful detector (b*, s*) on the same input, n counted from the start of the recursion; a = 1 - 1/Ts and c = 1 - 1/Tb are the per-sample decay factors.
- The baseline recursion is linear, so e_b(n) = c^n e_b(0) exactly.
- The scale difference obeys e_s(n) = a e_s(n-1) + (|y_n - b_n| - |y_n - b*_n|)/Ts, and the forcing term is at most |e_b(n)|/Ts in magnitude.
- Summing gives |e_s(n)| <= a^n |e_s(0)| + (1/Ts) |e_b(0)| sum_k a^(n-k) c^k. For Tb < Ts the sum is c (a^n - c^n)/(a - c) <= a^n c Tb Ts/(Ts - Tb). This reproduces Eq. (2), slightly tightened by the factor c.
- The Tb >= Ts case, (n/Ts) c^n, is also a valid bound.

The result is a standard contraction lemma. It bounds state error, not recall, and the authors say so. Their own data show that its ordering does not predict recall at matched bytes: L = 2 exceeds the reference by +0.023 to +0.040 at several slow structures (X100c), and the L sweep is non-monotone (X99b: L = 1 -0.032, L = 2 +0.016, L = 4 -0.007, L = 8 +0.003).

2.2 Observation 1 (window) is correct and close to trivial: a bounded-window function cannot equal an IIR state for every input. The useful content is the empirical coalescence of Q.16 decisions (W = 4/16/>32 pages), which was observed on the design signals only, not on flight calls.

2.3 Proposition 3 (supplement) is correct as a sufficient condition. Its terms: kappa is the mean of the event's normalized magnitude |g|; rho is the event's share of the page; n_e is the event's last sample; beta is the baseline ripple.
- Page MAD gives s_0 >= rho kappa A - O(sigma_w), and s_n >= a^n s_0 because |y - b| >= 0.
- The miss condition is therefore k C rho kappa a^(n_e) > 1 + beta.
- At rho = 1, k = 3, Ts = 2,048: 3 x 1.2533 x 0.604 x e^(-1) = 0.84 < 1, so it never holds. At Ts = 8,192 equality is reached near rho = 0.50. Both match the text.

The proposition is irrelevant to the reported losses unless events fill about half a page, and the authors argue they do not. That argument rests on 2.4.

2.4 The "a flight call fills about 0.06 of a page" premise is not supported by the authors' own extent data [re-analysis of results/X60_mechanism_extents.json, 338 calls].
- Median measured extent: 5.3 ms. IQR 1.5-18 ms; 90th percentile 79 ms.
- 17.8 % of calls have an extent of exactly one sample (1/24,000 s), i.e., the envelope rule in x60.call_extents (peak - 20 dB or floor + 3 dB on a 5 ms RMS envelope) degenerates.
- Nocturnal flight calls are generally described in the bioacoustics literature as lasting tens of milliseconds up to a few hundred milliseconds. A 5 ms median is not credible as a call duration.
- If true durations are 30-150 ms, a call fills 0.35 to more than 1 of an 85 ms page. It then also spills into page j-1, which would explain why page j-1 statistics (sketch, "Sk") do worse than L = 2 on BirdVox. X81 H-E points the same way: misses with L = 1 are 1.64 times more likely when a call sits in page j-1.

This affects Proposition 3's relevance, the "finite-strength regime" statement (Supp. p. 4; main text Sec. IV end), the interpretation of the oracle call mask (2.6), and the design guide (Sec. VI).

2.5 Metric and envelope (r1.envelope_at, interp_held_out).
- The primary metric is recall at exactly 10x true-event bytes, read on the held-out unit's own recall-bytes curve. The upper envelope is a running maximum with linear interpolation, and the structure is chosen on the other units.
- This is a per-unit oracle threshold. It is acceptable for comparing starts at equal output, and the paper discloses it in the text, but the abstract does not say "oracle operating point". The transferred-threshold numbers (X98c (b): -0.180 at 10x) agree, so the conclusion does not hinge on this.
- I checked that every detector/structure/unit cell in X98, X99b and X100 reaches 10x bytes within its knob grid [re-analysis], so no detector is penalized by an unreachable budget, except the fixed threshold (2.7).

2.6 The X66 call mask is broad, not "the calls' own samples".
- Mask = extent ± 240 samples (10 ms each side). With the 5.3 ms median extent, the mask covers a median of about 30 % of the page [re-analysis], centred on the annotated call.
- The random mask removes the same number of samples elsewhere in the page.
- K1 (+0.127) therefore shows that removing about a third of the page around the call lowers that page's scale and helps. It cannot separate the call's own samples from the call's neighbourhood. The authors acknowledge part of this.
- In the main text, "masking ... recovers the loss in point estimate (+0.02)" uses the registered metric against the across-page reference. On the paper's preferred byte-matched, page-scoped metric the call mask leaves -0.04/-0.06 (X66: -0.059, -0.121 to +0.003). The text should report the latter or both.

2.7 The fixed-threshold arm of X99/X99b is a grid artifact in magnitude, though not in direction [re-analysis of X99b curves, det FX].
- In five of six units even the highest knob (k = 6) produces 13.7x-29x the true-event bytes, so the budget is exceeded, not "never reached" as the text phrases it.
- envelope_at then interpolates linearly between (0, 0) and the first knob point (e.g., unit 03: 0.19 at 13.7x is turned into 0.14 at 10x; unit 01: 0.029 at 23x is turned into 0.012).
- Because recall is non-increasing as the threshold rises, FX recall at 10x is at most its recall at the k = 6 point. In those five units that point is already far below the reference at 10x (0.03/0.05/0.19/0.15/0.14 vs 0.27/0.23/0.51/0.44/0.30), so the direction of T4 holds.
- The one unit that reached the budget (unit 10) gave 0.57 vs 0.59.
- Revision: report T4 as a bound or extend the knob grid upward. Drop "-0.242" as an estimate.

2.8 Inference.
- The two-sided sign-flip minimum of 2/64 = 0.031 is computed correctly (x98.signflip). The t intervals are computed on six unit-level differences with 5 df.
- The six units are described as co-located and recorded on one night, so they are not independent replicates of the phenomenon: shared birds, weather and noise. The intervals quantify between-unit variation within one night, not across nights or sites. The paper says this in Limitations, but the abstract and conclusion still read as general statements.
- Units are weighted equally despite 35-304 scored calls per unit (X99b: unit 01 has 35 calls).
- No multiplicity correction is applied across roughly 20 confirmatory tests. The "one primary claim per data set" convention is acceptable only if the abstract restricts itself to those primaries. It currently also states secondary results (lookback vs sketch, structure-dependence) as findings.

2.9 The chance baseline (X91) is more damaging than the text admits.
- Page-local recall is at or below the 95 % chance quantile in four of six units: 01 0.147 vs 0.206; 02 0.300 vs 0.300; 05 0.273 vs 0.364; 10 0.134 vs 0.134.
- So "barely above chance" in the mean hides that page-local detection is indistinguishable from random event placement in most units.
- The stateful detector itself reaches 0.235-0.545 recall at precision 0.024-0.114.
- The phenomenon is therefore measured on a detector operating near its floor. This matters for external validity (Major 2) and for the mechanism (Major 1): near-random placement suggests that page-local alarms are being spent on call-free content, not only that calls are slightly masked.

2.10 Reference sensitivity. Closing events at page ends vs letting them run changes the stateful recall by 0.024 (-0.041 to -0.007). This bookkeeping effect is the same size as several secondary claims: lookback vs sketch 0.045, L = 2 over the reference +0.026, sketch -0.020. Those secondary differences should be presented as near the resolution of the metric.

## 3. Experimental support per main claim

| Claim | Support | Comment |
|---|---|---|
| C1. Page-local start loses recall on BirdVox flight calls at matched bytes | Strong within one night | X55, X62, X98, X99/X99b, X98c (16/16 cells), X100c (all Ts >= 2,048). Robust to metric, budget, structure, reference warm-up. One night, six co-located units. |
| C2. The loss replicates on independent data | Partial | NBM (X100): -0.073, registered, 6/6 folds; but folds are random files, labels are onsets of possibly incomplete annotations, and every detector selected Ts = 512. HARP/SoundTrap test (X75) not judged; right whale not evaluable; Antarctic blue whale inconclusive; fin whale and gunshots show no loss; pooled 20 units -0.054 (exploratory). |
| C3. "Why": the page's own events raise their own threshold | Not established | The authors concede this ("described, not established"). Median start fails as much as the mean ("no explanation"); top-energy block dropping recovers only 0.04-0.05; self-censoring changes nothing; the call mask covers about 30 % of the page; X82 inconclusive; selective-shift smoke test failed. An alternative (loss of inter-page contrast, Major 1) fits all of these at least as well. |
| C4. Starts that exclude the page's events recover the loss | Mostly, with exceptions | True at the selected structures. But on NBM at Ts >= 2,048 (Tb = 32) the sketch and page j-1 starts still lose 0.047-0.059 with intervals excluding zero (X100c). NBM (a) at 5x: sketch -0.038, 6/6 folds lower. NBM (b) at 20x: sketch -0.079, 6/6 lower (X98c). "Recover" in the abstract overstates this. |
| C5. Two pages of lookback recall more than the stored sketch | BirdVox only | +0.045 (0.012-0.078) on X98; on NBM the sign changes with Tb (-0.041 to +0.010). Confounded with which page's statistics are used (Major 4). The contribution bullet and conclusion state it without qualification. |
| C6. Within-page remedies, including CFAR-style censoring, fail | Supported | X97 is clean, and the explanation (censoring at k changes only pages that already crossed k) is correct and informative. Median failure is unexplained. |
| C7. Same loss for recursive STA/LTA | Loss yes; remedy no | X93: page-local -0.35; but L = 2 still -0.12 (-0.34 to +0.10). "Generalizes across detectors" applies to the loss only; lookback is not shown to fix STA/LTA. Same segments as X55. |
| C8. An adaptive threshold is required (R4) | Direction yes; size no | FX bound argument (2.7). |
| C9. Datapath bit-exact; scan 4.8-11x faster at similar energy | Bit-exactness strong; speed and energy modelled | The comparison is against a static Cortex-M4 bound, not a measurement. Energy parity needs clock gating that is not implemented. Overlapped transfer is not shown on the board. The RV32IM energy uses a Cortex-M4 per-cycle figure. |

## 4. Major issues (most severe first)

M1. The title's "Why" is not demonstrated, and a simpler competing mechanism is not ruled out.

The proposed mechanism is self-masking: a call's samples inflate the page MAD and raise its own threshold. An alternative fits the data at least as well: per-page normalization removes the inter-page energy contrast that an amplitude detector uses. Under matched bytes this pushes alarms onto quiet, call-free pages, whose Gaussian tails now cross the lowered knob. Evidence for the alternative:
- Page-local placement is at chance in four of six units (2.9).
- A median start, which is robust to 6 % contamination, fails as much as the mean.
- Dropping the top-energy blocks helps little.
- Longer blocks help (4-page block -0.026; page-length test X56), as one would expect from restoring contrast.
- The broad oracle mask helps because it selectively lowers the scale of call pages only. That is label information injected into the per-page threshold allocation, which the random-mask control does not match.

The two accounts overlap (a call page's contrast is partly the call itself). But they make different predictions, which the authors can test with the existing pipeline:
(a) Report, for each detector at the selected operating point, the share of the byte budget spent on call-free pages and call-free trials (63 % of trials have no call).
(b) Run two hybrid oracles: page-local start only on pages containing a call (stateful elsewhere), and page-local start only on call-free pages (stateful on call pages). Self-masking predicts the loss lives in the first; contrast removal predicts a substantial share in the second.
(c) Plot the per-call miss probability against the call's share of its page's MAD, using a validated extent (M3), and against the page's MAD relative to the running scale.
(d) Explain the median result by measuring how much a call actually moves the page median of |y - m|.

Until this is done, retitle (e.g., "Page-level normalization loses recall ...") and move the mechanism to a clearly labelled hypothesis.

M2. External validity: one night, a near-floor detector, and one independent data set at the fast structure.
- The registered evidence on natural data is one BirdVox night (six co-located units, fresh segments of the same recordings; the 10x budget was chosen after the loss had been seen in an exploratory analysis of the same recordings) plus NBM.
- The detector is a one-sided amplitude threshold on a band-passed waveform, with stateful precision 0.06 and page-local at chance in most units. It is not the PCEN/spectrogram front end whose block-wise use the introduction cites as "common practice" ([1] 75 s segments, [2] per-spectrogram mean).
- By the paper's own page-length and Ts results, normalizing a 75 s block with sub-second time constants sits in the regime where the loss is small. The introduction therefore implies more about practice than the experiments show.
- On NBM every detector picked Ts = 512, where the start error decays within a page.

Revisions:
(a) Add one genuinely new registered data set of the target type, with recorder identity known, and preferably several nights or sites (a second BirdVox-like full-night deployment, or NBM with recordist/site-grouped folds instead of random file folds).
(b) Add one stronger front end (e.g., a band-energy envelope or PCEN-like normalized spectral-band detector) to show that the loss is not specific to a near-chance amplitude detector.
(c) Use a hierarchical analysis (calls within trials within units; cluster bootstrap over trials within unit, and across units) and report per-unit call counts next to the per-unit differences.
(d) Restrict the abstract and conclusion to "on one night of six co-located recorders and one independent collection".

M3. The event-share premise is wrong as measured, and the extent estimator must be fixed.
- The 0.06-of-a-page figure and the "finite-strength regime" conclusion come from an envelope rule that gives a 5.3 ms median and 18 % one-sample extents (2.4).
- This matters in three places: whether Proposition 3 applies to flight calls at Ts = 8,192 (rho of about 0.5 would put calls inside its regime); how to read X66 (the mask is mostly margin); and why page j-1 statistics underperform two-page lookback (calls spanning page boundaries).
- Revision: measure durations from annotated boxes. NBM labels carry start/end and frequency bounds; for BirdVox, hand-annotate a random subset or use a validated onset/offset method. Report the distribution of call share per page and the fraction of calls that cross a page boundary, then redo the Proposition 3 relevance statement and the X81/X66 interpretation with these numbers.

M4. Sketch vs lookback is confounded, so the design guide may be wrong.
- The sketch is the statistics of page j-1. Lookback L = 2 starts from page j-2's statistics and replays two pages. If calls span page boundaries (M3), page j-1 is contaminated by the same call, and the comparison measures "j-1 vs j-2", not "stored vs replayed".
- NBM's P2 arm (page j-2 statistics, zero reads) was equivalent to L = 2 (N3), and the authors' changelog records that this was seen in exploration on X98/X99 before X100.
- A zero-read multi-page sketch is the obvious missing baseline: combine the stored 17-value sketches of pages j-2...j-4, or an exponentially weighted combination. So is an aligned multi-page block (-0.026 on X99b). Neither appears in Table III's cost comparison.
- The design guide was also written from X100b/X100c, which are re-analyses of already-seen curves; the ledger gives no commit for X98c and X100c, only "(rule ...)".
- Revision: add sketch(j-2), a multi-page sketch and an aligned 4-page block as arms in one registered fresh-segment test with costs in Table III. Until then, qualify the lookback-vs-sketch statements in the abstract, contributions and conclusion as BirdVox-only and structure-dependent.

M5. The accuracy problem and the accelerator serve different regimes, so the paper's argument does not close.
- For a whole-night or long contiguous scan, the workload that motivates the datapath (Sec. III), a converged warm-up costs W pages out of 421,875 and gives the stateful answer. Starts barely matter.
- For short or point queries, where the start matters, the paper itself concludes that "point queries need no accelerator" (0.38 vs 1.67 ms).
- R2 (same answer in every query) is asserted, not measured, and warm-up meets it in practice where decisions coalesce (observed on design signals).
- The energy argument ends in parity: about one rescan a day for both designs, only with unimplemented clock gating, against a static Cortex-M4 bound. What remains is latency within a host session whose length is not measured.
- Revision: define and measure (or simulate from real host traces) a query mix where both the start and the read path bind. Alternatively, split the contribution and present the datapath as an enabling implementation, without claiming system-level gain beyond latency.

M6. Protocol evolution limits the confirmatory weight of the registered tests.
- The ledger shows about 20 registered tests in roughly 48 hours, each designed in response to the previous result or an internal review, all on the same night's recordings.
- The registry is a private git repository (acknowledged, unverifiable).
- Several changes after seeing results altered verdicts or claims: X99 to X99b removed Ts = 65,536 after X99, which turned T3 from "lookback better" into "inconclusive"; the text's "a run up to 65,536 agreed" omits this. The X100 arms Sk/P2 were added after exploratory findings. The X82 box deviation flipped a verdict. The 10x budget was chosen after the 2x test failed.
- This is far better than no registration, but it is not the same as a single frozen confirmation.
- Revision: deposit the rule commits in a public, time-stamped archive (Zenodo/OSF snapshot of the repository history) now, not "with the final version". Designate one frozen pipeline and run it once on the new data of M2(a). State in the abstract that the operating point is a per-unit oracle threshold (with the transferred-threshold value alongside).

## 5. Minor issues

1. Sec. V: "In an exploratory re-analysis ... (Fig. 1)". Fig. 1 shows X98 and X100, not the exploratory re-analysis of the first two samples. Fix the cross-reference.
2. Sec. V, X99: rephrase "that threshold never reached the byte budget in five of six units" (it exceeded it at every knob) and report the bound from 2.7.
3. Sec. V: "a run up to 65,536 agreed". State that T1 agreed and T3 changed from "lookback better" to "inconclusive".
4. The X82 registered-box arm is uninterpretable: a 10 s box on 85 ms pages masks whole pages, and the code falls back to the previous page when fewer than 256 samples remain, so the "call mask" becomes a previous-page start. The random mask then removed 90 % of page-local misses (0.021 vs 0.206). Report it as uninformative instead of "inconclusive", or drop it.
5. Table II mixes two references, three metrics, two samples and design-signal byte ratios in one grid. Split it into a registered byte-matched table (X98/X100) and a supplementary table.
6. Internal test IDs (X55, X62, X81 ...) throughout the main text impede reading. Use descriptive names and keep IDs in the supplement.
7. Sec. VI, "lookback approached the reference as L grew": non-monotone (L = 2 overshoots, L = 4 below). Say "L >= 4 lies within 0.007".
8. "Generalizes across detectors" (STA/LTA) should add that L = 2 still lost 0.12 for STA/LTA.
9. NBM truth uses label onsets with ±50 ms tolerance, while detections are placed at the envelope peak. For calls longer than about 50 ms, correct detections can be scored as misses. Report a sensitivity analysis with box-overlap matching.
10. NBM folds are random files, and recordings from the same recordist/site can fall into different folds (structure-selection leakage, small grid). Group by recordist if the metadata allow.
11. Scored windows are short (48 pages, about 4 s per BirdVox trial; 63 % without calls) and pooled within unit. Report the trial-level distribution and how many trials contribute the calls.
12. X81: the surrogate is not matched in error size on call pages (acknowledged), so "exogeneity is necessary" is not identified. Rephrase as "an error aligned with the page's calls matters".
13. Table I: the RV32IM energy is computed from the nRF52840 (Cortex-M4) per-cycle figure. State this in the row, not only the footnote, or use an RV32 figure.
14. Abstract: about 250 words, dense with secondary results. Keep the primary loss, the independent replication with its structure caveat, and the hardware result.
15. "Co-located" units: state the inter-unit distances, which bear on independence.
16. Seismic "running mean loses nothing at L = 0" and ECG "no loss" are useful negative controls. Give them a single "when page-local is enough" table with the event share and Ts/P ratio, which would start the predictor the paper says it lacks.

## 6. Decision probabilities

Now: reject 40 / major revision 47 / minor revision 11 / accept 2.

If the top three major issues (M1 mechanism decomposition, M2 new independent data and stronger front end, M3 validated event share) were resolved: reject 15 / major revision 37 / minor revision 40 / accept 8.

## 7. Single most valuable change

Turn the "why" into a tested, quantitative predictor:
- Measure true call extents (boxes on NBM; a validated subset on BirdVox).
- Run the two hybrid oracles (page-local start only on call pages vs only on call-free pages) and report the byte budget spent on call-free pages.
- Show on both data sets that per-call miss probability follows the call's share of its page's MAD, if self-masking is right, or the page's contrast relative to the running scale, if contrast removal is right.

This one analysis decides the title claim, fixes the 0.06 premise, explains the median-start failure and the j-1 vs j-2 effect, and gives readers the rule the paper currently says it cannot provide: which data will lose.
