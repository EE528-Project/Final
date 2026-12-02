# Review J11 (methodology): "Adaptive Event Detection on the Flash Read Path of Archival Sensor Nodes: Page-Local Normalization Versus State Lookback"

Reviewer profile: signal detection (CFAR, adaptive thresholds, STA/LTA, recursive estimators), bioacoustic/seismic event detection, experimental methodology and statistics. Material read: main_sensj.pdf/.tex, supplement.pdf, SPEC/experiments.md (rules X52-X97), results/ (X55, X56, X62, X66, X75, X77, X78, X81, X82, X91, X93, X97 and their curves/code where needed). Some numbers below are my own recomputations from the released curve files; they are marked "(recomputed)".

---

## 1. Summary

The paper treats a recursive adaptive detector (running-mean baseline b and mean-absolute-deviation scale s, threshold k*C*s) run on the flash read path of an archival recorder whose configuration is chosen at query time. It argues that if a page's answer may not depend on the query (R2) and reads are bounded (R3), the answer is a function of a bounded page window (Observation 1), so the design freedom is the recursion's start state. It compares (a) page-local starts (page mean and MAD, "endogenous"), (b) bounded lookback (replay from page j-L, "exogenous") and variants. It proves a contraction bound for lookback (Proposition 2) and a self-masking result for page-statistics starts with events that fill a large share of a page (Proposition 3). Empirically, on BirdVox-full-night (one night, six recorders), page-local detection loses 0.19 (X55) and 0.13 (X62) of held-out recall against a stateful detector at a byte budget of 10x the true-event bytes. Two pages of lookback come within about 0.05 in point estimate. A set of cause tests (call masking vs random masking, a surrogate exogeneity test, page-length sweep, self-censoring) attributes the loss to the calls' own samples in the start statistics. Independent recordings give only descriptive or inconclusive results. The second half describes a read-path datapath (page buffer, reversed replay, staggered state slots, STA/LTA lane), bit-exact in RTL and on an FPGA with a flash emulator, with post-layout sky130 estimates.

Overall assessment. The authors are unusually transparent: the ledger reports failed and non-evaluable tests, and Section VIII lists most limitations. But transparency does not fix the evidential gaps. The central empirical claim (page-level normalization loses events) rests on one night of six co-located recorders. The second registered test is borderline (upper bound -0.001, p = 0.0625). The independent-data primary test was not judged. The "equal output bytes" premise does not hold on the held-out units. Several cause tests have design flaws that weaken the causal reading the text gives them. The analytical section is correct but does not explain the observed results: the proven regimes are not the regime of the data, and the contraction rate is not what makes lookback work at the selected time constants. Finally, the accuracy case for the lookback hardware against a much cheaper write-time previous-page sketch is supported only by exploratory injected-signal data. On flight calls the cheap alternative is as good as lookback. These issues go to the paper's main claims, not to presentation.

---

## 2. Correctness of the analysis

### 2.1 Observation 1 (bounded window)

Correctness. The argument holds as stated: if all queries containing page j must agree (R2) and a query starting at j may read only pages j-L..j plus write-time storage (R3), then the answer for page j is a function of those inputs. The IIR remark is also right in substance. A perturbation arbitrarily far in the past moves the state. With a sample placed close enough to the threshold, the decision flips, so no bounded-window function reproduces the stateful decisions for all inputs.

Problems:
- **R3 is stated asymmetrically.** The introduction says a query "may read only a small constant number of pages beyond those it covers". That allows reads after the covered pages, and the paper itself tests a next-page start (X81 H-B). Observation 1 should use the window j-L..j+L'. Otherwise the statement is narrower than the requirement it is derived from.
- **"The hardware's only freedom is how it starts the recursion" is overstated.** Observation 1 has a second consequence the paper does not draw: any finite-window adaptive detector whose window is at most L*P samples meets R6 exactly under lookback. The seismic result confirms this ("one page of lookback restores by construction because the window fits in a page"). The choice of detector family (IIR vs finite-window, e.g. sliding MAD/median over the previous W samples) is therefore also a freedom. R4 requires adaptation, not an IIR. The paper should either justify the IIR running mean (cost, accuracy on these data) against a finite-window adaptive detector, or drop "only".
- **Decisions vs states.** Observation 1 is about the decision map, but the follow-up text and Proposition 2 reason about states. A one-line lemma for decisions would make the IIR claim precise: for any bounded-window map, construct an input whose decision at some sample in page j differs.
- **Stored state vs R1.** The text argues that stored state "belongs to another configuration". However, the 17-value previous-page sketch (raw mean plus 16-lag autocovariance) is filter-independent. It needs no time constants, so it satisfies R1-R3 at 1/q reads. That makes it a direct competitor to lookback, not a footnote (see Major issue 2).

### 2.2 Proposition 2 (lookback converges)

Derivation check. Write a = 1 - 1/Ts and c = 1 - 1/Tb. From (1), e_b(n) = c^n e_b(0). Then e_s(n) = a e_s(n-1) + (|y_n - b_n| - |y_n - b*_n|)/Ts. The increment is bounded by |e_b(n)|/Ts. Summing, |e_s(n)| <= a^n |e_s(0)| + (1/Ts) * sum_{k=1..n} a^(n-k) c^k |e_b(0)| = a^n |e_s(0)| + c*Tb*(a^n - c^n)/(Ts - Tb) * |e_b(0)|, which is at most a^n [ |e_s(0)| + Tb/(Ts - Tb) |e_b(0)| ] for Tb < Ts. Eq. (2) is correct. The Tb >= Ts variant, (n/Ts) c^n |e_b(0)|, is a valid but loose bound. The exact closed form c*Tb*(c^n - a^n)/(Tb - Ts) is tighter and just as easy to state. The decision-perturbation condition is also correct.

Problems:
- **The rate is not what makes lookback work at the time constants actually selected.** In X55 the held-out selection picks Ts = 8,192 for the stateful detector and for L = 2 lookback in all six units (recomputed from results/X55_birdvox_curves.csv.gz with the paper's selection rule). At Ts = 8,192 the contraction factor is (1 - 1/8192)^2048, about 0.78, for L = 1, and (1 - 1/8192)^4096, about 0.61, for L = 2. Lookback therefore removes only 22-39 % of the start error, yet it recovers essentially all of the recall. X78 shows the same: at Ts = 8,192, L = 2 only halves the fraction of disagreeing samples relative to L = 0 (0.0005 vs 0.0010-0.0011). Near calls the reduction is about 5x (0.0018 vs 0.0087-0.0105). X81 points the same way: a previous-page start with no recursion at all misses 0.32 of reference calls, against 0.29 for L = 1. The operative property is that page j-L's statistics usually contain no call (exogeneity), not convergence. The contribution bullet ("lookback's state error contracts by (1 - 1/Ts)^{LP}") is true but describes a mechanism the data do not use. The paper should say this plainly. It should also stop presenting the contraction as the reason lookback works on flight calls.
- **The fixed-point floor is asserted ("stops at a floor set by its rounding") but not quantified.** Give the floor in Q.16 LSBs as a function of Ts, or remove the claim.
- **The reference is not the whole-log state.** Because the "stateful" detector is cold-started at the segment start, it is itself lookback with L >= 16 pages. This is acceptable at Ts <= 8,192 (about e^-4 residual by page 16), but the text should say it.

### 2.3 Proposition 3 (page-statistics start can miss arbitrarily strong events)

Derivation check. s_0 >= rho*kappa*A - O(sigma_w) is fine for a zero-mean event (the page mean is not moved by A). Note that kappa is the mean of |g| over the event samples. s_n >= a^n s_0 follows from |y - b| >= 0. The numerator bound y_n - b_n <= (1 + beta)A omits the background term. It should read (1 + beta)A + O(sigma_w), which is harmless as A grows without bound. The miss condition k*C*rho*kappa*a^{n_e} > 1 + beta is correctly derived from the bound at the last event sample. I verified the numerical consequences. With k = 3, C = sqrt(pi/2) and kappa = 0.604, the maximum over rho of k*C*kappa*rho*exp(-rho*P/Ts) at Ts = P is 2.27 * 0.368 = 0.84 < 1, so the condition never holds. At Ts = 8,192 it first holds near rho = 0.51. The beta values (1-4 % for Tb = 32-128 at 8 samples per cycle) match the EMA's gain at that frequency.

Problems:
- **The proven condition is vacuous for the data analysed.** It never holds for k = 3 and Ts <= 2,048, and it needs rho >= 0.51 at Ts = 8,192. A flight call fills about 0.06 of a page. The text concedes this ("a finite-strength regime that Proposition 3 does not size"). Yet the abstract and the contributions advertise "can miss arbitrarily strong events above a proven share of the page" as part of the problem analysis. As written, the analysis does not bear on the main empirical result. That is an overclaim of relevance, not of correctness.
- **The empirical threshold rho*(n_on) is not proven** (the text says so), and its check uses tone bursts at 10^4 times the noise. For STA/LTA the registered prediction failed in 0 of 12 settings (X93). The post hoc kappa-free form agrees only to within 1-18 %. That is a loose fit after the fact, not agreement.
- **There is a missed opportunity where the proposition does apply.** In X82 the HARP blue-whale calls fill about 0.63-0.76 of a 4.1 s page (X75 table, length/page). The selected configurations there are Ts = 8,192 with k = 4.5-4.75. At k = 4.75 the proven miss condition holds from rho of about 0.31 for an event at the page start (k*C*kappa = 3.60, and rho*exp(-rho/4) > 0.284). These units are exactly where Proposition 3 makes a testable, call-level prediction: which calls are missed, as a function of rho and n_e, independent of SNR. X79 instead found that the missed calls were the weaker ones, and that share/rho* agreed in 1 of 3 units. That is evidence against the proposition's mechanism being the operative one even where it applies. It should be reported as such, not only listed in the ledger.
- **What would make Section IV useful.** The paper already measures (i) the threshold rise that the page-local start causes at calls (median 10 %, IQR 4-21 %) and (ii) the margin distribution of the missed calls (peaks at 1.06-1.37 times the threshold, IQR). A simple model, recall loss ~ P(margin < 1 + threshold rise), integrated over the joint distribution, predicts the size of the loss. It could be tested on the second sample and on independent units. Without something like this, Section IV is a set of standard facts (window argument, contraction, CA-CFAR self-masking) that do not predict the results.

---

## 3. Experimental support per main claim

### Claim A: page-level normalization loses events on flight calls (X55, X62, X69, X91, Fig. 1)

- **Data and independence.** One night, six networked units deployed around one site. They share weather, migration intensity and probably individual birds. For inference beyond this night the effective sample is one site-night. The six units are clusters within it, not independent replicates. The "second registered test" uses fresh segments of the same six recordings, so it replicates over time within the night, not over recorders or nights. The paper says this, but the abstract's "two registered tests" invites the reader to count two replications.
- **Amount of data actually scored.** X55 uses 360 segments x 48 scored pages x 85 ms = 24.6 min of audio and 252 calls. X62 uses about 2.05 h and 1,196 calls (audio durations recomputed from segment counts). The dataset has about 35,000 annotated calls. In X55 the per-unit differences rest on a handful of calls. Stateful finds 100 calls in total and page-local finds 50. In unit 01 the counts are 8 vs 5 of 34, and in unit 05 they are 12 vs 6 of 22 (recomputed). There is no reason given for not running all six full nights. The page-local detector is cheap, and full nights would make per-unit recall precise and allow call-level modelling.
- **"Equal output bytes" is not what was tested.** The knob is chosen so that the mean byte ratio over the five training units is at most 10. On the held-out unit the realized ratio is not controlled. Recomputed from the curve files with the paper's selection rule, the held-out ratios in X55 range from 1.9 to 22.4. Unit 05's stateful detector runs at 22.4x and unit 07's page-local detector at 1.9x against the stateful detector's 3.9x. Mean realized ratios are 8.7 (stateful) vs 9.8 (page-local) in X55, and 6.6 vs 10.3 in X62. In X62 unit 01, page-local beats stateful (0.296 vs 0.235), but at 23.0x vs 8.6x the bytes. On average the mismatch favours page-local, so the sign of the loss is probably not an artefact. But the abstract's "at equal output bytes" is false for the registered metric. The per-unit differences also mix operating points, which inflates their variance. The cause is a coarse knob grid (steps of 0.25 in k), with byte ratio varying steeply in k. The interpolated re-analysis (Fig. 1, "R1b") reduces this but is exploratory and still does not match bytes on the held-out unit.
- **Pre-registration.** The operating point (10x) was fixed after the X52 test failed at 2x and after an exploratory re-analysis of X52 showed a loss at 5-20x. This is acknowledged. The fresh draws protect against segment overfitting only.
- **The X55 registered control failed and is not reported in the main text.** The control "page-scoped events within +-0.03" failed (+0.024, -0.013 to +0.061). Later analyses switch the reference to the page-scoped stateful detector (D2p) where that enlarges the loss. This happens in Fig. 1, in the interpolated column of Table II and in the independent-data tests (X75, X77). On X75 the switch matters: page-local minus D2p is -0.075, but page-local minus D2, the registered BirdVox reference, is -0.026 (0.621 vs 0.647, X75 secondary table). The pooled independent estimate (-0.054) is likewise against D2p. The paper should fix one reference across all analyses or report both everywhere.
- **Statistics.** Six-unit t intervals (5 df) over leave-one-unit-out folds. The folds share 4 of 5 training units, so the per-unit held-out values are not independent and the t interval is optimistic. The X62 replication passes with an upper bound of -0.001 and an exact sign-flip p of 0.0625 (5 of 6 units negative). That is a pass on the letter of the rule but fragile evidence.
- **Chance baseline (X91).** Well designed (per-trial counts, same matching, 1,000 repetitions), and the loss exceeds the chance difference (+0.21, all six units). But it also shows that page-local is only 1.9x chance precision, and that all detectors run at precision 0.03-0.06. In this regime about 94-97 % of output bytes are false alarms, and recall is driven by a few near-threshold calls (X78: under 0.1 % of samples disagree). The finding is real for this amplitude detector. Its relevance to how flight calls are actually detected (spectro-temporal features, PCEN plus classifiers) is not shown.
- **Q.16 equivalence (X69).** Convincing: integer and float agree within 0.006.

Verdict: supported for this night, these six units and this amplitude detector at this operating point. Not supported as a general statement about page-level normalization.

### Claim B: the calls' own samples in the start statistics cause the loss (X60, X61, X66, X81, X82, X56, X97)

- **X66 (call mask vs matched random mask) is the best-designed test in the paper.** It uses fresh data relative to the smoke test, a matched sample count and a pre-specified metric, and gives +0.127 (0.108-0.147) with all six units positive. Caveats:
  - The "call" mask is energy-defined (X60 rule: within +-75 ms of the annotation, the 5 ms RMS-envelope region above max(peak/10, 1.41 x floor), plus 10 ms on each side). It is therefore matched to the random mask in count but not in energy. The text concedes this.
  - K2 ("random mask has no effect within 0.05") passes, but its interval (+0.004 to +0.047) excludes zero.
  - Under X66's own primary metric, call masking leaves -0.059 (-0.121 to +0.003) against D2p. "Recovers the loss in point estimate (+0.02)" quotes the registered-metric number, not the primary one.
- **Inconsistency with block trimming.** A flight call fills about 0.06 of a page, roughly one of the 16 blocks of 128 samples. If the calls were the high-energy content of their pages, dropping the 2 or 4 highest-energy blocks (X61 B2/B4) should remove most of their contribution. It recovers only 0.04-0.05. There are two possible explanations, and the paper must tell which holds:
  - (a) The calls are not the highest-energy content (they are weak; peaks 1.06-1.37 x threshold). Then the paper must show how such weak content raises the scale by a median of 10 %, and why an energy-defined mask catches it when energy-ranked trimming does not.
  - (b) Trimming lowers the scale on call-free pages, raises false alarms there and forces a higher knob. The oracle mask, by contrast, acts only on call pages.
  Report the threshold rise at calls and the false-alarm change on call-free pages under B2. Without this, the mask result cannot be cleanly attributed to "the calls' own samples".
- **X81 H-A cannot separate exogeneity from error size.** The surrogate adds to page j the relative page-local start error of a random other page j' of the same segment. Most pages contain no call (221 of 360 X55 trials contain none), so on call pages the surrogate draws mostly small, call-free errors. A lower miss rate (0.23 vs 0.78) is what the error-size explanation predicts too. The limitation sentence ("not matched in error size on the pages with calls") understates this: the test cannot answer the question it was registered to answer. The reported "p = 0.0000" comes from a six-unit bootstrap in which every unit's ratio is already below 0.5 (0.13-0.45, recomputed from the X81 table). It carries no information beyond "6 of 6". A valid version draws j' from pages that contain calls, matched on call energy and position, or applies page j's own error magnitude with a shifted alignment.
- **X82 (outside BirdVox) has a degenerate control.** The units were chosen after the loss was seen (stated). There are 3 units, and the segment bootstrap ignores unit clustering. More importantly, in host/exp2/x82.py the random mask is a single run of length min(box, P) placed only in the box's first page, at the position of least overlap with the call boxes. The call boxes cover about 0.75-0.9 of a 4.1 s page for the HARP units (1.2 x call length, length/page 0.63-0.76). The SoundTrap unit (MB01_02) uses an assumed 10 s box +-10 % against 8.2 s pages. Consequences:
  - (i) Mr unavoidably overlaps the calls, which is consistent with the failed K2' (-0.080).
  - (ii) M masks every page a box spans. When fewer than 256 samples remain it falls back to the previous page's unmasked samples, which turns M into a previous-page (exogenous) start on many pages.
  K1' therefore partly compares "previous-page start" with "partially masked own page". It is not a matched-mask test, and the main text's "+0.34 pooled and on every unit" should not be presented as replicating the BirdVox mechanism.
- **X56 (page length) does not discriminate.** Any start-transient explanation predicts the same shrinkage, because a longer page means the start error decays over a larger part of the page. At P = 8,192, P >= Ts for every Ts in the grid. The endogenous backward-pass start follows page-local exactly at all four P values. The P = 8,192 interval (-0.154 to +0.114) is also wide. This is consistent with contamination but is not evidence for it over alternatives.
- **X97 (self-censoring) is close to a tautology as registered.** Censoring above the detection knob k changes only pages that already crossed k. The authors' own note confirms it changed true positives in 65 of 68,040 rows, and recall is identical in every unit. Censoring at 3 was not selected held-out. A fair "standard CFAR remedy" comparison would select the censoring level and guard width as part of the structure on the training units, or use rank-based censoring (OS-CFAR at a chosen rank, or CMLD with a fixed number of censored cells). The abstract's "self-censoring the start did not remove the loss" reports a test that could not have come out otherwise.
- **SM6 failed.** The purely selective threshold shift at a fixed setting was a no-go, so, as the authors say, the mechanism is "described, not established". The abstract and conclusion ("the calls' own samples ... account for most of the loss") are stronger than that.

Verdict: X66 supports "masking energy around annotated calls in the start statistics recovers about 60 % of the loss more than a count-matched random mask". The broader causal claims (exogeneity, the mechanism outside BirdVox, robustness of the account) are not supported by the tests cited for them.

### Claim C: two pages of lookback recover the stateful answer

- **No equivalence was shown on natural data.** Both six-unit +-0.05 tests were not passed and could hardly pass (half-width about 0.06; the authors note this). The abstract leads with the point estimate.
- **Lookback beats the reference.** L = 2 exceeds the stateful detector (+0.05 and +0.04). A detector that restarts from page j-2 forgets events earlier than j-2, while the stateful detector keeps them masked. Lookback is therefore a different detector, plausibly better on clustered calls. R6 (agree with the stateful detector) is not the objective lookback is meeting. The paper should either evaluate R6 directly (decision agreement near calls) or stop framing lookback as an approximation of the state.
- **X75 equivalence is partly by construction.** G2 - D2p is +0.000 +-0.012 on seven units, but in the units where both chose the same configuration, 3 of 4 folds use Ts = 512. There L = 2 means 4,096 samples, or 8 Ts, a residual of e^-8, about 3e-4. Report the equivalence restricted to folds with Ts >= P. That is the regime where the question matters.
- **The previous-page sketch matches lookback wherever natural data are available.** Table II: page j-1 statistics +0.03 / +0.01, stored 17-value sketch +0.03 / +0.00 against lookback L = 2 at +0.05 / +0.04. On X75, the recency sketch gives -0.004 against G2's +0.000. The only evidence that lookback is needed over a write-time sketch is the design signals: injected half-sine pulses, exploratory, with the sketch at 1.13 (CI 0.92-1.39, crossing 1). Page-local itself is only 1.20 (0.98-1.48) there. See Major issue 2.

### Claim D: recursive STA/LTA "loses recall likewise" (X93)

- The loss is confirmed (-0.35), but on the same 360 segments as X55. It generalizes across detectors, not data, as the text says.
- **Lookback does not recover STA/LTA:** L = 2 gives -0.12 (-0.34 to +0.10). In unit 01, lookback reaches 0.15 vs the stateful detector's 0.62. The abstract and conclusion state the STA/LTA loss but omit the failed recovery. The architecture claim ("STA/LTA adds one lane per slot") implies lookback serves STA/LTA, which these data do not show.
- The page-local STA/LTA start sets a = s from the page MAD, so the ratio starts at exactly 1 on every page. That is a design choice that may enlarge the loss. Justify it or test an alternative (e.g., a started at the page's short-window average).
- The registered synthetic prediction failed in 0 of 12 settings (see 2.3).

### Claim E: generalization beyond BirdVox (Section VII)

- The independent primary test (X75) was not judged: 7 of 16 units were feasible against the 8 required. Earlier tests were not evaluable or were inconclusive (X57, X67, X72). All pre-specified predictors of loss size failed (X75 C3). The pooled -0.054 is post hoc and against D2p (see Claim A).
- On seismic picks the running mean loses nothing, and the windowed STA/LTA loss is -0.014. The introduction's disagreement rates (15.3 % and 71.8 % of pages, apparently from design signals at Ts = 512) do not translate into recall loss on the data where they are most relevant.
- That the amplitude detector is feasible on only 7 of 16 battery-recorder units (2 of 9 HARP) limits the practical relevance of every accuracy comparison.

Verdict: the conditions in "When page-local detection is enough" are anecdotes, as Section VIII concedes. The abstract should not imply generality.

### Multiplicity and registration

There are more than 30 registered criteria with no correction (stated). Several "registered" tests reuse the X55 segments that had already been explored many times (X56, X60, X61, X93, X97). Registration fixes the analysis but not the provenance of the hypothesis. The registry is a private repository, so registration cannot be verified (stated). For a paper whose credibility rests on registration, the repository, or at least a commit-hash-verifiable archive, should be available to reviewers now, not "with the final version".

---

## 4. Major issues (most severe first)

**M1. The evidence for the central loss claim is narrow, and the headline premise is misstated.**
One site-night with six co-located units; a borderline second test (upper bound -0.001, p = 0.0625); independent primary not judged; byte budgets not matched on held-out units (realized 1.9-22.4x, recomputed); a reference switch (D2 vs D2p) that moves the independent effect from -0.075 to -0.026; and a regime (precision 0.03-0.06) that no deployed flight-call detector operates in.
Revisions:
- (a) Run all six full nights (all ~35k calls), not 25 min of segments. Analyse at call level with a mixed-effects logistic model (call nested in unit, detector as fixed effect), with bytes matched on the held-out unit by interpolating the held-out unit's own curve at the knob chosen on the others, or report full per-unit recall-vs-bytes curves with an area metric.
- (b) Fix one reference (D2 or D2p) for every analysis and report the other as sensitivity.
- (c) Replace "at equal output bytes" with what was done.
- (d) Report the failed X55 control in the main text.
- (e) Either obtain a judged independent replication (more nights or sites of flight-call recordings where the stateful detector is feasible, sized from the observed between-unit SD), or recast the paper's claim explicitly as "on one night of BirdVox".

**M2. The accuracy justification for the lookback hardware over a write-time previous-page sketch is not established, and lookback fails to recover STA/LTA.**
On flight calls, previous-page statistics and the 17-value sketch (1/q reads, no slots) are as close to the stateful detector as L = 2. On X75 the recency sketch is too. The case for slots rests on exploratory injected-pulse design signals whose confidence intervals cross 1. For STA/LTA, L = 2 leaves -0.12 with an interval to -0.34. The X75 equivalence comes mostly from Ts = 512 folds, where it holds by construction.
Revisions:
- (a) Register a test, on data not used in design, of L = 2 vs the 17-value sketch with a pre-specified margin. Include data with within-page background change, which is the claimed reason for lookback.
- (b) Give the write-time energy of the 17-value sketch (16 MACs per written sample), not only of the 147-value sketch, and put both in Table I.
- (c) Report the X75 equivalence restricted to Ts >= P.
- (d) State in the abstract and conclusion that lookback did not recover STA/LTA (-0.12), and either test larger L or stagger for STA/LTA or narrow the architecture's claim.

**M3. Several cause tests cannot carry the causal reading the text gives them.**
- X81 H-A surrogate errors come mostly from call-free pages, so the test does not separate exogeneity from error size.
- X82's random mask overlaps the calls, and its call mask falls back to the previous page for long calls (box 0.75-0.9 of a page, or 12 s against 8.2 s pages).
- X56 does not discriminate contamination from any start transient.
- X97's censoring at k is near-tautological.
- The call mask is energy-defined, while energy-ranked trimming recovers only 0.04.
Revisions:
- (a) Redo H-A with a surrogate drawn from call-bearing pages matched on call energy and position.
- (b) Redo X82 with a random mask confined to call-free samples of the same pages, the same total length per page and no previous-page fallback (or apply the fallback identically to both arms), with a unit-level analysis.
- (c) For X61/B2, report the threshold rise at calls and the false-alarm change on call-free pages, to resolve the trimming paradox.
- (d) Select the censoring level and guard held-out (or use OS-CFAR or CMLD) before claiming that "the standard CFAR remedy" fails.
- (e) Until then, write "consistent with" rather than "account for" or "cause", and drop "exogeneity sets the loss".

**M4. The analysis does not explain the results.**
Proposition 2's rate is not the operative mechanism at the selected Ts (L = 2 removes 39 % of the start error at Ts = 8,192, yet recovers all the recall). Proposition 3 is vacuous at the data's rho (needs rho >= 0.51 at k = 3, Ts = 8,192; calls fill 0.06). Its STA/LTA extension failed its registered check. Where it applies (HARP, X82 configurations), the observed misses followed SNR, not share (X79).
Revisions:
- (a) Re-scope the contribution bullet: the theory states standard facts and does not predict the loss.
- (b) Add a predictive model from the measured threshold-rise and margin distributions and test it on the second sample and on X75.
- (c) Test Proposition 3's call-level prediction on the HARP units, where it applies, and report the result in the main text.

**M5. The baseline and detector choice limit relevance.**
- Page-level normalization is presented as a natural design, but no prior system that uses it is cited. PCEN [23] is a causal recursive normalizer, i.e., the stateful option.
- The CFAR literature's standard remedy for self-masking is a lagging or guarded reference window [20], [21], which is what lookback is. Within detection, the paper therefore largely confirms a known CFAR result in a new setting.
- The amplitude detector has precision 0.03-0.06 on flight calls and is infeasible on 9 of 16 independent units.
Revisions:
- (a) Cite or demonstrate real systems that restart normalization per block or page.
- (b) Include a finite-window adaptive detector, which is exact under lookback by Observation 1.
- (c) State plainly that the detection novelty is the read-path setting (R2), not the masking phenomenon.

**M6. Statistical reporting.**
- The t intervals over leave-one-unit-out folds ignore fold dependence.
- Bootstrap p-values over 6 units (X81) or over segments ignoring unit clustering (X82) are uninformative or anti-conservative.
- There is no multiplicity control across more than 30 criteria. Registration is unverifiable.
Revisions:
- (a) Use a permutation or nested-CV procedure that respects fold dependence, or a mixed model (see M1).
- (b) Report exact sign-flip p with its 1/32 floor instead of bootstrap p = 0.0000.
- (c) Name the confirmatory family in the main text and apply Holm within it.
- (d) Give reviewers access to the rule repository now.

---

## 5. Minor issues

1. Introduction: the data set, configuration and scoring behind "15.3 % of pages" and "71.8 %" are not stated. They appear to come from design-signal consistency runs at a single configuration (Ts = 512), and they do not predict recall loss (seismic: -0.014; the running mean loses nothing). State the source, or replace them with near-call disagreement rates on the evaluation data (X78 has them).
2. "16.8 or more warm-up pages on average before every page agrees": define the criterion (exact decision equality on all pages? over which data and configurations?).
3. Abstract: "with recall barely above chance" grammatically attaches to both detectors. Only page-local is near chance (1.9x precision; +0.083 recall).
4. The 15-sample history read requires the previous NAND page to be read (tR is paid per page, whatever the column count). "1/q reads" for page-local and the one-page query times should account for it, or the history should be shown to be cached.
5. Table II mixes references (D2 in the "registered" column, D2p in the "interpolated" column). Say so in the column headers, not only in the footnote.
6. "The random mask has no effect within 0.05" (X66 K2): its interval excludes zero (+0.004 to +0.047). Write "a small effect, below 0.05".
7. "Masking ... recovers the loss in point estimate (+0.02)": under X66's primary metric it leaves -0.06. Quote both.
8. Proposition 3: add the O(sigma_w) term to the numerator bound, and state that kappa is the mean of |g| over the event's support. Consider calling it a Remark, since its proven regime is not exercised.
9. Proposition 2: give the exact Tb >= Ts bound instead of the loose (n/Ts) form.
10. Fig. 1: show per-unit curves (or the spread) and the realized byte ratio on the held-out unit; the mean curves hide the operating-point mismatch.
11. X81: report the per-unit ratios (0.13-0.45) rather than "p = 0.0000".
12. X93: justify the a = s page-local initialization of STA/LTA.
13. "Similar estimated energy" (abstract, conclusion): it holds only with clock gating that the layout does not implement. Ungated (9.7-24.6 µJ per page), the datapath exceeds the Cortex-M4 bound at slow reads. Put the condition in the abstract sentence.
14. The Cortex-M4 figure is a static bound, not a measurement. Say "bound" in Table I's stage name (done) and in every speed-up statement (mostly done; check Section IX).
15. BirdVox units are mains- or battery-agnostic single-board computers ("power supply not specified"). The link between the accuracy data and the low-power node of Section III is rhetorical; keep the disclaimer, but avoid "signals of the kind that low-power recorders capture" as if it were established.
16. Data availability: for a registration-based argument, scripts, seeds and rule commits should be available at review (an anonymized archive is enough).
17. Readability: almost every sentence carries several numbers, with intervals and test codes. For a Sensors J readership, move the cause-test details to a table with one row per test (question, design, control, result, limitation) and keep the prose to verdicts.
18. Observation 1 should allow lookahead (j+L'), consistent with R3 and X81 H-B.

---

## 6. Decision probabilities

If submitted now:
- Reject: 50
- Major revision: 40
- Minor revision: 8
- Accept: 2

If the top three major issues (M1-M3) were resolved, meaning a judged replication beyond one night with matched bytes and a fixed reference, a registered lookback-vs-sketch test (plus an honest STA/LTA statement), and valid surrogate and mask controls:
- Reject: 15
- Major revision: 40
- Minor revision: 38
- Accept: 7

The residual reject and major mass reflects M4-M5. The detection contribution is close to a known CFAR result, and the theory does not predict the data. Some reviewers will see the paper as a hardware paper with an under-powered accuracy study, or the reverse.

---

## 7. Single most valuable change

Run one pre-registered confirmatory test on recordings not used so far: new nights or sites of flight-call recordings, sized from the observed between-unit SD so that 12 or more units are feasible. It should compare page-local, the 17-value previous-page sketch and lookback L = 2 against one fixed stateful reference, with bytes matched on each held-out unit and a call-level mixed-effects analysis. This single test settles whether the loss generalizes beyond one BirdVox night (M1), and whether the slot hardware is needed over a write-time sketch costing 17 values per page (M2). Those are the two questions on which both halves of the paper depend.
