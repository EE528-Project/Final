# Review J15 (methodology): "Adaptive Event Detection on Archived Flash Pages: Why Page-Level Normalization Fails, Three Exogenous Starts, and a Read-Path Datapath"

Reviewer profile: IEEE Sensors Journal. Expertise: signal detection (CFAR, adaptive thresholds, STA/LTA, recursive estimators), bioacoustic event detection, experimental methodology and statistics.

Material read: main_sensj.pdf/.tex (10 pages), supplement.pdf, SPEC/experiments.md (X81, X82, X98 to X100b rules), results/X55, X60, X62, X66, X81, X82, X91, X93, X97, X98, X98c, X99, X99b, X100, X100b, and code in host/exp2 (r1.py, x52.py, x55.py, x60.py, x82.py, x75.py, x98c.py, x100b.py).

My own re-analyses use the authors' curve files and functions (envelope_at, per_group, interp, transferred, tint). They were run from scripts in a session scratchpad and are exploratory. No repository file was changed.
- (R1) Lookback versus sketch, paired, under both metrics and at budgets of 3, 5, 10 and 20 times the true-event bytes (X98 and X100 curves).
- (R2) Fixed-structure comparisons at every Tb in the grids, not only Tb = 32 (X98, X100 and X99b curves), with exact sign-flip p.
- (R3) The lookback L sweep at fixed structures for Tb = 32 and Tb = 128 (X99b curves).

---

## 1. Summary

The paper studies a recursive running-mean detector, with baseline b and scale s, run on a recorder's archived 4 KB flash pages. The detector's configuration is chosen at query time, so the recursion must be started on every page. The main claim is that starting it from the page's own statistics ("page-local") loses recall because the page's events inflate their own threshold, which the authors compare to CFAR target masking.

Evidence for the claim:
- One BirdVox night, six units, recall at 10 times the true-event bytes with a per-unit oracle operating point (X98): page-local recalls 0.191 less than a page-scoped stateful reference (-0.248 to -0.135, 6/6 units).
- Earlier registered tests on the same night (X55, X62).
- An extended-grid test with a 96-page warm-up reference (X99/X99b: -0.129).
- An independent, curated European nocturnal-migration set (NBM, X100: -0.073).

The paper also compares three "exogenous" starts and offers a design guide: lookback over L earlier pages, a stored 17-value write-time sketch, and a converged warm-up. It gives a short analysis (a window observation, a contraction bound for lookback, a proposition that a page-statistics start can miss arbitrarily strong events) and presents an FPGA/sky130 datapath that supports all starts.

The main loss result is robust within this night. It holds across budgets of 3 to 20 times, with oracle and transferred thresholds, against two references, and in Q.16 integer arithmetic. The paper is also unusually candid about failed controls and predictions.

Three things are not supported as stated:
- The design-guide comparison (lookback beats sketch at Ts >= 2,048 "on both data sets") depends on fixing Tb = 32. At Tb = 128 or 512 the advantage vanishes on NBM and is not significant on BirdVox at Ts = 2,048.
- The causal account ("exogeneity is necessary") is contradicted by the authors' own endogenous arms. Its key controls (X81 surrogate, X66 and X82 random masks) are not matched to what they are meant to control.
- The account of why lookback works (convergence to the stateful state, Prop. 2) does not match the data: L = 2 overshoots the converged reference at three of four slow structures, and recall is not monotone in L.

## 2. Correctness of the analysis

**Detector (1) and C.** In the tex, C = sqrt(pi/2). This is the correct factor from mean absolute deviation to standard deviation for a Gaussian. (pdftotext renders the radical as a stray "p".)

**Observation 1.** Correct and essentially trivial: an IIR recursion with no stored state cannot be reproduced exactly by a function of a bounded window for every input. The second half ("in Q.16 decisions coalesce ... once W reaches 4, 16, >32") is an empirical observation on the design signals, not part of the observation. It was not checked on flight calls. At Ts = 8,192, the reference's choice in every BirdVox unit, coalescence was not reached within 32 pages. "A converged warm-up is thus exact in practice" is therefore unverified at the flight-call operating point, and Sec. VI and the Conclusion should not rely on it there.

**Proposition 2.** I re-derived it. Since b is linear, e_b(n) = (1-1/Tb)^n e_b(0). Since s_n uses the updated b_n, | |y-b| - |y-b*| | <= |e_b(n)|. Summing the geometric series gives

  |e_s(n)| <= a^n |e_s(0)| + (Tb/(Ts-Tb)) (a^n - c^n) |e_b(0)|, with a = 1-1/Ts and c = 1-1/Tb,

which is bounded by (2). The Tb >= Ts case is also right to first order. The decision-perturbation statement follows from the triangle inequality. The bound is correct but loose (X78 reports it as 2 to 5 times the observed value).

More importantly, it does not explain the empirical behaviour. At the structures the data select (Ts = 8,192 to 32,768), lookback L = 2 leaves c = 0.61 to 0.94 of the start error, yet it matches or exceeds the reference (Section 4, M1). The text should not offer Prop. 2 as the reason lookback works.

**Proposition 3.** Correct as stated.
- s0 >= rho*kappa*A - O(sigma_w) follows from the triangle inequality on the page mean of |y - m|.
- s_n >= a^n s0 follows from |y - b| >= 0.
- The miss condition is evaluated at the worst sample n_e.

I reproduced the numbers: with k = 3, C = 1.2533 and kappa = 0.604, kC*kappa = 2.27. The condition 2.27*rho*exp(-rho*P/Ts) > 1 + beta never holds for Ts <= 2,048 (maximum 0.84 at rho = 1) and holds from rho of about 0.51 at Ts = 8,192.

The proposition is irrelevant to every data set in the paper, as the authors partly concede: losses occur for calls near threshold, not for strong events covering half a page. The "Checks" paragraph supports the irrelevance with "a single flight call fills about 0.06 of a page". That figure comes from x60.call_extents, which uses an RMS envelope with a 5 ms window (ENV = 120 samples) and a -20 dB / floor + 3 dB rule. The median extent it reports (5 ms, IQR 2 to 18 ms; results/X60_mechanism_starts.md) equals the envelope's own window length. The estimator is at its resolution floor and measures only the loud core of faint calls. Passerine flight calls typically last tens of milliseconds. The page share of a call, and hence which regime applies, is not established.

**Synthetic STA/LTA check (X93).** The registered prediction failed in 0 of 12 settings. The post-hoc kappa-free form lies 1 to 18 % below the observed share. An 18 % miss is not a confirmation, and the text correctly labels it post hoc.

**Statistics.**
- 95 % t intervals over six unit means (5 df) and exact sign-flip tests. With n = 6, two-sided p = 0.031 means only "all six units have the same sign". The repeated "p = 0.031, the smallest possible" adds nothing beyond "6/6".
- Unit means are unweighted although calls per unit range from 64 to 304 (X98) and 35 to 155 (X99). This is acceptable but should be stated.
- The NBM "groups" are random file partitions. A t interval over six random folds measures between-file variance under an independence assumption, not between-site or between-recorder variance. The -0.088 to -0.057 interval is therefore likely too narrow for any generalization beyond these files. Fold-level sign tests ("all folds") are nearly guaranteed by any consistent mean shift.
- The envelope (r1.envelope_at) takes a running maximum and interpolates linearly between knob points. An interpolated point between two knobs is achievable only by randomizing between them. This is harmless for comparisons (all arms are treated alike) but makes absolute recalls slightly optimistic.
- No multiplicity correction is applied across the many secondary comparisons that the abstract and design guide foreground (lookback versus sketch, equivalence, fixed-structure cells). The supplement says only the page-local cost is primary. The abstract should reflect that hierarchy.

## 3. Experimental support per main claim

**C1. Page-local detection loses recall on flight calls (BirdVox).** Supported within one night.
- X98, matched bytes with a per-unit oracle threshold: -0.191 (-0.248 to -0.135), 6/6.
- X98c: holds at 3, 5, 10 and 20 times the budget under both the oracle and the transferred threshold, 6/6 in all 16 cells.
- X99b: -0.129 against a 96-page warm-up reference.
- X69: Q.16 integer arithmetic agrees.

Caveats:
- All BirdVox tests are draws from the same ten hours of six units, and the operating point (10 times) was fixed after exploratory analysis of the same recordings.
- The detector is weak. In X91, page-local recall lies at or below the 95 % chance quantile in four of six units: 01 0.147 vs 0.206; 02 0.300 vs 0.300; 05 0.273 vs 0.364; 10 0.134 vs 0.134.
- The loss depends strongly on Ts/P. My R2 shows that at Ts = 512 the BirdVox page-local loss is -0.031 (-0.066 to +0.004) at Tb = 32 and -0.008 (n.s.) at Tb = 128 in X99b. The effect is a slow-normalizer, short-page effect, not a general failure of page-level normalization.

**C2. The loss replicates on independent data (NBM).** Partly supported.
- N1: -0.073 (-0.088 to -0.057). It holds at every structure in R2 (-0.063 to -0.122, 6/6 folds), so the NBM loss is robust to the structure.
- Caveats: the folds are random file partitions, and labels are onsets of species annotations filtered by frequency overlap, with completeness not guaranteed.
- Scored call density (about 3 to 4.6 per trial against about 0.6 per trial in BirdVox X98) suggests clips centred on vocal activity, not the mostly empty night archive of Sec. III. The paper should say what the files are.
- The X75 independent test was not judged, and the pooled independent units (-0.054) are post hoc.

**C3. NBM lookback L = 2 is "equivalent to the reference within 0.05".** True but uninformative. Every detector chose Ts = 512 on NBM, where (1-1/512)^(2P) is about 3e-4, so equivalence holds by construction. The abstract presents it as a replication. At Ts = 2,048 with Tb = 32, L = 2 is below the reference by -0.018 (-0.026 to -0.010, 6/6).

**C4. Of the exogenous starts, lookback beats the sketch at matched bytes, and at fixed Ts >= 2,048 on both data sets (design guide, abstract).** Supported at BirdVox Ts = 8,192 only; fragile elsewhere (M1).
- X98 Q2 (-0.045, 6/6) is a correct registered result. R1 shows the BirdVox direction is consistent across budgets and metrics (sketch minus L = 2 lies between -0.007 and -0.047 in all eight cells).
- On NBM, R1 gives mixed signs under the transferred threshold: +0.006 and +0.010 at 5 and 10 times, and -0.078 at 20 times.
- The fixed-structure claim (X100b) holds at the Tb = 32 slice it was computed on, but not at other Tb (M1).

**C5. Within-page remedies fail (median, block dropping, self-censoring).** Supported descriptively. X97, as registered (censoring at the detection knob), is null by construction: censoring only changes pages where the first pass already crossed k. Only censoring at 3 is informative, and it is post hoc.

**C6. The cause is the page's events in the start statistics; exogeneity is necessary.** Not established (M2).

**C7. Lookback approaches the reference monotonically as L grows (Sec. VI; supplement: "fixed-structure L sweep monotone").** Holds only at Tb = 32, Ts = 8,192 (M1).

**C8. Recursive STA/LTA shows the same loss (X93).** Page-local -0.347 (-0.563 to -0.131) on the same segments, with per-unit page-local recall as low as 0.00 (unit 01). It shows that the effect generalizes across detectors, not across data. L = 2 does not recover the loss (-0.122, -0.342 to +0.099).

**C9. Hardware claims (bit-exactness, throughput, energy).** Bit-exactness is well supported (284/284 board runs; per-page = whole-request checks). Energy and throughput rest on a datasheet model, a static Cortex-M4 bound, a flash emulator, and a sky130 estimate that assumes clock gating which is not implemented. The paper says all of this. These are outside my main remit, but the Sensors J reader should know that no energy number is measured on a sensor node.

## 4. Major issues (most severe first)

### M1. The design guide and the lookback account depend on a single Tb slice and on the time-constant choice. The supporting tables overstate monotonicity and equivalence.

The abstract and Sec. VI state: "at a fixed scale time constant of 2,048 samples or more, two pages of lookback recalled more than the sketch on both data sets". X100b fixes Tb = 32 (the rule says so; the paper does not). My R2 recomputed the same comparison at the other Tb values in the authors' grids (sketch minus L = 2, recall at 10 times, own envelope; mean, 95 % t, groups lower):

| data | Tb | Ts = 2,048 | Ts = 8,192 |
|---|---|---|---|
| NBM | 32 | -0.041 (-0.079 to -0.003), 5/6 | -0.024 (-0.047 to -0.001), 6/6 |
| NBM | 128 | -0.023 (-0.053 to +0.007), 5/6 | +0.002 (-0.011 to +0.015), 2/6 |
| NBM | 512 | -0.010 (-0.030 to +0.011), 5/6 | +0.010 (-0.004 to +0.024), 0/6 |
| BirdVox X98 | 32 | -0.017 (-0.035 to -0.000), 6/6 | -0.042 (-0.074 to -0.011), 6/6 |
| BirdVox X98 | 128 | -0.004 (-0.024 to +0.015), 4/6 | -0.031 (-0.057 to -0.005), 5/6 |
| BirdVox X98 | 512 | -0.007 (-0.021 to +0.007), 4/6 | -0.034 (-0.056 to -0.013), 5/6 |

The claim survives only at BirdVox Ts = 8,192. On NBM with Tb >= 128 the sketch is as good as lookback, or better in all six folds at Tb = 512, Ts = 8,192. Tb was not justified. In X99, page-local and block normalization chose Tb = 128 at held-out selection.

Lookback does not "approach the reference" monotonically. R3, the L sweep at fixed structures (X99b, difference from the 96-page warm-up reference for L = 1, 2, 4, 8):

| Tb | Ts | L = 1 | L = 2 | L = 4 | L = 8 |
|---|---|---|---|---|---|
| 32 | 8,192 | -0.032 | +0.001 | +0.002 | +0.003 |
| 32 | 32,768 | -0.012 | +0.031 | -0.001 | +0.005 |
| 128 | 8,192 | -0.034 | +0.031 (+0.002 to +0.061) | +0.011 | +0.002 |
| 128 | 32,768 | -0.007 | +0.040 | +0.016 | +0.013 |

The supplement's "fixed-structure L sweep monotone" is true at one structure (the one the text quotes) and false at the other three slow structures. The robust pattern is that L = 1 is below the reference, L = 2 overshoots it, and L >= 4 returns toward it. L = 1 minus L = 2 is -0.065 (-0.113 to -0.018, 6/6) at Tb = 128, Ts = 8,192.

A start that recalls more than the converged stateful detector at c = 0.61 to 0.94 is not approximating that detector. It is a different detector whose threshold at page j is set mainly by page j-2. This is closer to a CFAR guard gap than to convergence.

NBM's guard-gap arm (P2, page j-2 statistics, zero reads, registered as N3/N4) appears only in the supplement. At Tb = 32 and Ts >= 2,048 it is no better than the sketch (P2 minus L = 2: -0.041, 6/6, and -0.023, 6/6). This is evidence in favour of lookback's replay on NBM that the paper omits. The SPEC addendum to X100 records exploratory BirdVox values (P2 minus L = 2: -0.009 on X98, +0.012 on X99), pointing the other way. Both belong in the paper.

Other overstatements:
- "a run up to 65,536 agreed": X99 (65,536 grid) judged T3 "lookback better" (-0.054, -0.101 to -0.006). X99b judged it inconclusive (-0.042, -0.086 to +0.002). The verdict changed.
- Under X99 metric (b), lookback L = 1 lies -0.057 (-0.099 to -0.016) below the reference. Only page-local's metric (b) value is in the paper.

*Revision.*
- Replace the single-number start comparisons with a full fixed-structure table: Tb x Ts on both data sets, all starts (page-local, sketch, page j-1 and j-2 statistics, L = 1, 2, 4, 8, B4, warm-up), with the contraction factor in each cell and both metrics.
- Rewrite the design guide from that table. State the Tb dependence and that L = 2 can exceed the reference.
- Remove "monotone" and "agreed".
- Report the NBM P2 result in the main text.
- Drop Prop. 2 as the explanation of lookback's accuracy, or test the guard-gap account explicitly.

### M2. The causal account is not established, and its key controls are mismatched.

(a) **"Exogeneity is necessary but not sufficient" (Sec. V) is contradicted by the paper's own endogenous arms.**
- Aligned 4-page block normalization contains the page's events, yet it lies -0.026 (n.s.) from the reference in X99b, and -0.006 to -0.015 at Tb = 128 per structure.
- The call-masked start is computed from page j's own samples.
- X56 shows the loss shrinking to -0.02 at 341 ms pages.

Dilution of contamination is enough. The parsimonious account is the CA-CFAR one: the share of event energy in the reference window, reduced by a longer window, a guard gap or censoring.

(b) **The X81 surrogate is not matched in error size where it matters.** The registered rule calls it "error-size matched", but it applies the relative error of a random other page j' of the same segment. X81 has 1,081 labelled calls over pages 16 to 62 of 1,800 segments, so at most about 1.3 % of pages hold a call, and the donor page is almost always call-free. The surrogate therefore imposes call-free start errors on call pages. Its finding (R = 0.30) is exactly what the error-size hypothesis predicts. H-A cannot separate exogeneity from error magnitude. The limitations sentence ("not matched in error size on the pages with calls") understates this: the test is uninformative for its stated question.

(c) **X66's random mask controls the wrong thing.** Masking the same number of samples at random positions removes mostly background, so it changes s0 little whatever the mechanism. The informative control is an energy-matched mask: the same number of the page's highest-energy non-call samples, or samples matched in |y - m| distribution. The label-free analogues the paper has (dropping the 2 or 4 highest-energy blocks: +0.04 to +0.05; censoring at 3: +0.05; median start: no gain) recover a quarter or less of what the oracle mask recovers.

In addition, the main text says the oracle mask "recovers the loss in point estimate (+0.02)". That figure is against the events-across-pages reference the paper abandoned. Against the page-scoped reference used everywhere else, it leaves -0.059 (-0.121 to +0.003) in X66, and -0.04 / -0.06 in Table II.

(d) **The median-start anomaly is left unexplained, and the call-extent measurement (Section 2) is the likely reason.** A median of |y - m| is robust to a 6 % contamination but not to energy spread over a large share of the page. If calls actually cover tens of milliseconds, as the 5 ms floor of the extent estimator suggests they may, the median failure, the block-dropping failure and the success of a mask with a 10 ms margin on each side all fit one picture.

(e) **X82 (outside BirdVox) is not a matched mask test on long calls.**
- Pages are 4.1 s (HARP, 500 Hz) and 8.2 s (SoundTrap, 250 Hz). Blue whale call boxes span several pages.
- In host/exp2/x82.py, random_mask places at most min(box length, P) masked samples, only in the page where the box starts. The call mask covers every page of the box. Beyond the first page, the two arms differ in masked amount, so they are not matched.
- Where a page and its predecessor are both inside a box, the "call-masked" start falls back to other samples. In that case the test measures something closer to an exogenous start than to removal of contamination.
- For the SoundTrap unit the code centres a 10 s box on the label (st = lab - 5,000 ms). The registration says "[onset, onset + 10 s]". Please verify which was intended. If labels are onsets, this is a deviation from the registered rule.
- The registered check that the random mask has no effect failed (-0.080).

*Revision.*
- Report s0/s* (page-local, median, masked, censored-at-3 and L = 2 starts, each over the stateful scale) separately for pages with and without calls.
- Re-measure call extents from spectrograms or annotation boxes for a labelled subset and report the page-share distribution.
- Replace the random-mask control with an energy-matched non-call mask.
- Re-specify X82's random mask so it is matched per page.
- Delete "necessary".
- State the mechanism as "contamination share of the reference window" and test it with dilution (B2, B4) and guard-gap arms in one registered analysis.

### M3. The evidence base does not support the generality of the title and abstract, and the registration offers limited protection.

- **One night.** The confirmatory BirdVox evidence comes from one night of six units. "Fresh segments" are fresh draws from the same night, with the same species mix, noise and recorders. Whether the "co-located" units hear the same birds is not stated. If they do, the six-unit df is overstated.
- **Rapid, review-driven testing.** X98, X99, X99b, X100, X100b and X98c were all fixed on 12-02 between about 11:00 and 13:00, in direct response to reviews, on recordings whose results were largely known. X100 was amended (N3/N4) after an exploratory finding. The registration repository is private.
- **Strongest independent evidence.** Only X100 (NBM, curated files, random folds) is a genuinely independent test. Its loss (-0.073) is 38 % of BirdVox's and was obtained at Ts = 512.
- **Detector near chance.** The BirdVox detector operates near chance (X91; precision 0.03 to 0.06). The effect size may be inflated by working near the detector's floor, where a 10 % threshold change moves many calls. Whether the loss persists with a stronger front end is untested. PCEN on band energies would be the natural choice, since PCEN is itself a recursive EMA normalizer that would face the same start problem.
- **Title.** "Why Page-Level Normalization Fails" is a general claim. The data show failure when Ts >= P on flight calls (BirdVox), a moderate loss on curated NBM clips, and no or small loss on seismic, gunshots, fin whale pulses, ABZ calls and ECG.

*Revision.*
- Rescope the title, e.g. "When page-level normalization fails".
- Put BirdVox and NBM effect sizes and their Ts dependence in the abstract.
- State in the abstract that matched bytes use a per-unit oracle threshold (the transferred value is -0.180).
- Run one pre-specified primary analysis, with a public timestamp (OSF or Zenodo hash), on genuinely new data (another BirdVox-like night or site, or the NBM test-set files if the training files were used), across a Ts range and a budget range.
- Use recordist, site or session clustering for NBM if the metadata permit; otherwise say the interval is conditional on file independence.

### M4. The stated objective (R6) and the measured outcome (recall) diverge, and the warm-up recommendation is unverified where it matters.

R6 defines accuracy as equality with the whole-log stateful decisions. Recall against labels is what is measured, and bounded starts exceed the reference: L = 2 at +0.026 in X98, and up to +0.040 at fixed structures (M1). Decision agreement with the stateful detector on flight calls is never reported.

The design guide recommends a converged warm-up "when reads are cheap" because it gives "the stateful answer at little cost". Its exactness was observed only on design signals and not within 32 pages at Ts = 8,192. The quoted energy (649.3 µJ) is a design-signal geometric mean.

*Revision.*
- Report decision agreement (per page, per event) with a long-warm-up reference on BirdVox at the selected structures, for warm-up W = 16, 32, 64 and 96 and for L = 1, 2, 4.
- State which objective the hardware choices serve: fidelity to a host-side reference, or detection performance.
- If detection performance is the objective, drop "exact" as a merit and treat the stateful detector as one competitor.

### M5. The analysis does not address the regime where the losses occur.

Prop. 3 sizes events covering more than half a page at Ts = 8,192, a regime no data set reaches. Prop. 2 does not explain lookback's accuracy (M1). The relevant regime is weak calls near threshold, and the paper already has the ingredients for a first-order model:
- per-call stateful peak margin mu = (y - b*)/(kCs*) - 1;
- per-page start inflation delta(n), approximately a^n (s0 - s*_0)/s*_n.

A call is missed if delta at its peak exceeds mu.

*Revision.* Predict per-call misses from (mu, delta) on X81's call table, using X81_calls.csv.gz and the X81_ref files, and compare predicted and observed per-unit losses. This would replace a proposition that sizes an irrelevant regime with one that predicts the observed loss. It would also test the contamination account (M2) directly. Move Prop. 3 to the Supplement.

### M6. Reporting fidelity.

Several statements do not match the ledger or the result files:
- "a run up to 65,536 agreed" (the T3 verdict changed);
- "fixed-structure L sweep monotone" (supplement; holds at one of four slow structures);
- "masking the calls recovers the loss in point estimate (+0.02)" (against the abandoned reference);
- "at 512 samples all such starts coincide": on NBM the sketch, Sk and P2 are 0.013 to 0.014 below the reference in 4 to 5 of 6 folds, and on BirdVox Sk is +0.012 (+0.002 to +0.022);
- X98c's NBM cell where the sketch loses -0.079 (-0.108 to -0.050, 6/6) at 20 times with a transferred threshold is not reported, although it bears directly on the design guide;
- X100b appears in the "Ledger of Registered Tests" with a verdict "met". It was a report-only re-analysis of seen curves, motivated by the observed Ts = 512 selection.

*Revision.* Correct each statement and mark X100b and X98c as re-analyses in the supplement.

## 5. Minor issues

1. **Intro.** "This is benign when the normalizer is fast relative to the block" is untested below Ts = P/4. At Ts = P/4 = 512 on NBM, page-local still loses -0.078 (-0.098 to -0.057, 6/6). Qualify it or give the Ts/P ratio at which it becomes benign.
2. **Sec. V, NBM fixed-structure numbers** (-0.117, -0.122, -0.059, ...). State that Tb = 32.
3. **Table II.**
   - "Page j-1's statistics (oracle)" uses no labels. "Oracle" here means exact stored statistics; call it "exact previous-page statistics".
   - The table mixes two references and two warm-ups across columns. Split it, or add a reference row per column.
4. **17-value sketch.** Its scale converts variance to MAD with a Gaussian factor (sqrt(2/pi)*sigma in x60.py), unlike the empirical MAD of the page-local start. The limitations state the Gaussian assumption only for the recency-weighted sketch. On heavy-tailed backgrounds the 17-value sketch is biased too.
5. **Fig. 1.**
   - The y-axis runs to 1.5 for a recall, and the legend covers the left panel.
   - The figure shows the two earlier samples, not the headline X98 sample or NBM. Show X98 and NBM with per-unit spread.
6. **X62** "replicated" rests on a t upper bound of -0.001 with sign-flip p = 0.0625. Call it borderline.
7. **Equivalence margins** vary across tests (0.02, 0.03, 0.05) without justification. Fix one margin from the smallest recall difference that changes a design decision, and give the power for six units (the half-width is about 0.03 to 0.06).
8. **Matching tolerance.** ±1,200 samples (±50 ms) with 1,200-sample merging is generous relative to an 85 ms page. With about 10 alarms per call, report the chance-recall level for each detector in the main table, not only in X91.
9. **Fixed-threshold baseline (T4).** It uses one per-unit constant from the first 8 pages. A block-adaptive or hourly noise estimate would be a fairer non-recursive comparator for R4.
10. **B4 cost.** B4 reads later pages of its block (a non-causal, query-shape-dependent read). Put its read cost and query-independence in Table III, since it is the cheapest competitor at Ts <= 8,192.
11. **STA/LTA (X93).** The intervals are very wide and unit 01's page-local recall is 0.00. Report per-unit values and do not use STA/LTA as support for the lookback datapath.
12. **Supplement wording.** "No multiplicity correction is applied across the confirmatory family". Then the abstract should carry only the primary per-data-set claims; label everything else secondary.
13. **Data availability.** "Will be released with the final version" prevents verification of a private registration. Provide an anonymised archive with code, trial lists, seeds and curve files at submission.
14. **Prose density.** The prose is ledger-dense, with many intervals and test IDs per sentence. One results table per question, with test IDs in the table, would make Sec. V readable.
15. **Abstract** "recall 0.191 lower". Add that this is absolute and is 49 % of the reference's recall.
16. **Hardware framing.** The Conclusion's "similar estimated energy only if its clock is gated" is honest. The abstract should also say that the energy numbers are modelled and that the board reads a flash emulator.

## 6. Decision probabilities

Current manuscript:

| reject | major revision | minor revision | accept |
|---|---|---|---|
| 35 | 52 | 11 | 2 |

The core empirical finding (page-local loss with a slow normalizer on BirdVox) is solid and transparently reported, and NBM gives a moderate independent replication. The practical contribution is the design guide and the start that justifies the slot hardware. It rests on a Tb = 32 slice and on a convergence account that the authors' own curves contradict. The mechanism claims use controls that are not matched to what they control. A reviewer who recomputes X100b at another Tb, as I did, will find M1 in minutes.

If M1 to M3 were resolved:
- M1: full Tb x Ts start table and a rewritten design guide;
- M2: matched controls, measured call extents, "necessary" removed;
- M3: rescoped title, abstract with both effect sizes and the oracle-threshold caveat, plus one publicly time-stamped analysis on new data.

| reject | major revision | minor revision | accept |
|---|---|---|---|
| 12 | 40 | 40 | 8 |

## 7. Single most valuable change

Replace the held-out single-number start comparisons, and the Tb = 32 X100b slice, with one complete fixed-structure table on both data sets. It should cover:
- every Tb and Ts in the grids;
- all starts: page-local, B2/B4, sketch, page j-1 and j-2 statistics, L = 1, 2, 4, 8, and a warm-up of 32 to 96 pages;
- both operating-point metrics;
- the contraction factor beside each lookback cell.

Rebuild the design guide and the explanation of why lookback works from that table. Under R1 the host can choose any (Tb, Ts), so this table is the evidence a designer needs.

The curves already exist, so it costs no new runs. It will show:
- the sketch-versus-lookback ranking reverses with Tb on NBM;
- L = 2 overshoots the converged reference at three of four slow structures;
- page-local's loss on BirdVox is a Ts >= P phenomenon.

These three facts change the abstract, the design guide and the argument for the slot hardware.
