# Review A3 — IEEE Internet of Things Journal (simulated, first round)

Manuscript: "Re-Triggering the Archive Before Retrieval: Query-Time Recursive Triggers over the Flash Log of Telemetry-Poor Geophysical Nodes" (main_iotj.tex, draft 2026-12-03, 5 pages compiled)

Reviewer background: sensor networks, ocean/geophysical instrumentation, embedded systems.

Checked against: results/X112_two_users.md, X112b_whale_filewise.md, X111_cut_dependence.md, X109_finite_window.md, smoke/SM13c_avo.md, smoke/SM15_harp_eq.md, X75_confirmatory.md, X77_pooled_independent.md, plus X43_seismic_lookback.md, X26_report.md, X60_mechanism_starts.md and ARGUMENT.md sections 16.6, 22, 35 where the text relied on them.

---

## Summary of the submission

The authors look at autonomous geophysical recorders (MERMAID floats, DART, polar stations, sea-floor hydrophones). These keep their raw data in flash and send triggered windows over very thin links. The proposal is to re-run a recursive trigger (running-mean normalizer or recursive STA/LTA) over the archived pages, with parameters chosen at query time, and send back only an event list. Because the recursive state depends on theta, it cannot be precomputed, so the paper treats the start of each page's recursion as the design variable. It compares:

- a page-local start (statistics of the page itself),
- a continuous warm-up of L pages before the query,
- a fixed-start, staggered-slot warm-up schedule, c(j) = max(0, s floor((j-L)/s)), which makes each page's answer independent of where the query begins (S5).

Three propositions are stated: (P) page-local is fine when events do not dominate the page, (A) warm-up length L* = ceil((T_s/P) ln(1/eps)), and (C) query-shape independence of the schedule. The evaluation uses Ridgecrest aftershocks, Iliamna VT events, DCLDE 2015 HARP hydrophones (earthquakes and blue-whale D calls), pooled whale/fish units, bird flight calls, a finite-window baseline and a coincidence-trigger consistency test. A read-path datapath on an FPGA with a flash emulator is reported as bit-exact.

## Overall assessment

The deployment problem is real and well motivated. The MERMAID "10 of 213" quote and the Werner-Allen "101 of 589" quote are good hooks, and the authors are unusually honest about failed predictions. The core technical contribution, however, is thin for a journal paper, and the evidence does not support several statements in the abstract.

1. In the very deployment the paper fixes as its reference (C1), the authors state that reads and energy do not bind. Then the design question reduces to "always warm up long enough, on epoch-aligned blocks". Proposition P and the per-query choice of start become moot, and the fixed-start schedule is a textbook epoch-aligned hopping window.
2. The paper's lead motivating example is hydrophone earthquakes. The paper's own data show the method cannot help there: recall at 10x the true-event bytes is 0.006 for every start, and recall 0.95 needs 5-47 % of the raw data.
3. The whale evidence that drives Proposition A consists of a post-hoc pick of 2 units from a registered test whose primary verdict was "not judged". The registered replication on new files was infeasible, and its one feasible unit failed the warm-up equivalence margin. That last result is omitted from the manuscript.
4. The consistency experiment compares a deliberately under-length continuous warm-up (L = 2 at T_s = 8,192, where L* = 12) against a deep-page reference. It never reports how far the proposed schedule's answers are from that reference, or whether query dependence actually harms network detection.

Each of these can be fixed, mostly by rewriting and a few reruns. The paper as written would not survive a first round at IoT-J.

---

## Detailed comments

### A. Problem definition and system model

A1. **Energy budget is not grounded in C1.** "74 J daily budget" is never sourced in this manuscript. It appears to come from a battery sensor node model (ARGUMENT 22, Table I of the companion paper), not from a MERMAID, DART or PASSCAL station. Floats and OBS packages carry lithium packs of order MJ, and their budget is dominated by buoyancy pumping, Iridium sessions and the ADC/hydrophone front end. The percentages in Sections III and VI.F (0.2-1.2 %) are therefore not meaningful for the deployment you claim. Either cite a real energy budget (MERMAID or an OBS datasheet) or present the energy numbers as relative (scan versus one Iridium session).

A2. **DART is a poor example.** It stores 15 s pressure samples and is not a 20-100 Hz triggered recorder. It supports "thin link + long archive" but not "recursive trigger at 20-100 Hz". Keep it in the introduction only as link context.

A3. **S5 is asserted, not derived.** "So that answers from different nodes and different times can be combined, cached and audited" is the entire justification for the requirement that drives Proposition C. No operational scenario is shown in which an inconsistent page answer causes harm: a wrong catalog entry, a missed coincidence, a cache miss with real cost. Section VI.C shows that coincidence triggers *change* (4.6-6.2 %), but not that they get *worse* against ground truth. You have 9,891 analyst picks at Ridgecrest, so measure it (see Top-5 #2).

A4. **The reads/energy argument undermines the method's need.** Section III says energy and latency do not bind. Section VI.F says the warm-up costs at most 13 reads and 0.4 mJ. Section VII says "where reads are free, as in C1, always warming up is a reasonable default." Then, in C1:
- (i) a day-long re-query reads the whole day anyway, so a streaming run (or a run from a fixed daily epoch) is free and exact;
- (ii) for interval queries, an epoch-aligned warm-up of L* pages is the obvious engineering answer.

Proposition P and the "choose the start per query" message matter only outside C1 (1 kHz vibration, 24 kHz acoustics), which the paper explicitly says is not its focus. The structure of the contribution is in tension with the deployment chosen to motivate it.

A5. **The "only design freedom" claim is false by the authors' own results.** The abstract and Section IV say the state "cannot be stored for parameters not yet chosen" and that "the only design freedom left is where each page's recursion starts." But the authors' own X60 shows a theta-independent write-time sketch: raw mean plus 16-lag autocovariance, 17 values per page, from which the filtered scale for any FIR can be computed. With zero extra reads it recovered the bird-call loss as well as lookback (+0.027 versus +0.013 for L = 1; CIs inconclusive). ARGUMENT section 16 concludes in so many words that the issue is "not unstorable, but storing costs per write". The companion manuscript (main_sensj) presents the sketch as a third start. Omitting it here is a necessity claim the evidence contradicts. A reviewer who knows the companion paper will consider this a serious misrepresentation.

A6. **Byte metric versus S2.** S2 (output fits 20 % of the daily link budget) is never evaluated. The byte metric counts a raw window per candidate. The HARP earthquake operating point is 1.9-11 MB per file. No table converts these to candidates per day, then to an 8-byte event list, then to a share of Iridium SBD, dial-up or modem capacity. Without this, "fits the link" is an assumption.

A7. **Baseline for the user is missing.** All comparisons are against "the streaming trigger with the same theta". The premise of the paper is that a theta chosen at query time beats the theta fixed before deployment. That premise is never measured. The Werner-Allen anecdote concerns a different system. One table would establish the value of re-triggering: recall of a default pre-deployment theta (e.g., Trnkoczy defaults) versus the held-out best query-time theta, on Ridgecrest and HARP.

### B. Theory

B1. **Proposition P is not a proposition.** It contains "about", "small" and "large" and has no proof. It is the CFAR masking effect (Rohling 1983, which you cite) restated for MAD normalization. Present it as an observation or a heuristic model, or make it quantitative. For example, state the effective threshold inflation k/(1-rho_E) and derive the expected recall loss from the margin distribution. Then test the predicted rho_E dependence. Your own X75 predictors (event density, label length per page) were all "not supported" (|rho| < 0.5, p > 0.39), which already contradicts the qualitative statement that loss tracks the events' share of the page.

B2. **Proposition A is a one-line geometric decay bound.** It also ignores coupling: the error in b feeds into |y - b| and so into s. That is fine as engineering guidance but not a contribution. More important: your own E1b shows that reaching eps = 0.05 in state does *not* give decision agreement (25-41 % of pages differ at T_s = 8,192). That makes L* a weak design rule for the S1 claim. The margin argument added after the fact ("flips with probability about f_m(0) k eps") is unvalidated.

B3. **Proposition C is correct but trivial.** The slot-reuse condition L - 1 < (m-1)s follows from s >= L/(m-1), and the read bound is q + L + s - 1 plus the FIR history page. The construction is the epoch-aligned hopping window (size L+s, advance s) of stream processors: Flink/Kafka Streams/Dataflow windows aligned to epoch 0 precisely so that results do not depend on when processing starts. It is also overlap-save with fixed block alignment. None of this literature is cited. Related Work cites Glacier and tail-canceling IIR as "the two ends of our slot schedule", which reads as an attempt to make a standard construction look novel. Pages j < L get less warm-up (W(j) = j). Say so.

B4. **S5 versus S1 trade-off is hidden.** With the schedule, every page's answer is a warm-up of L to L+s-1 pages. By X111, at T_s = 8,192 and L = 2 the start-of-query answer differs from the deep answer on 77 % of active pages, and at L* = 12 on 25-41 %. The schedule therefore makes every page consistently as different from streaming as the worst continuous-warm-up page. The manuscript presents the schedule as "approximates streaming like a warm-up" (Table I) and "changes none" (Table II) without stating this cost. The honest framing is that consistency is bought by deliberately pinning every page at the short-warm-up error.

### C. Evaluation

C1. **"All tests used rules and predictions registered before the data were scored" is false.** Several tests are not registered:
- Iliamna is exploratory, with the match window changed after a failed run.
- X77 is a post-hoc pooled description ("all three tests were already seen").
- X111 E1c was added after E1.
- X112b is exploratory.
- For Ridgecrest (X26/X43) I found no registration in the result files, yet Table II labels it "(registered)".

Label each row precisely, and drop the blanket sentence.

C2. **The whale rows misrepresent their status.**
- "HARP blue whale, 2 units (registered)": these are 2 of 7 included units in X75. X75's primary verdict was "not judged: power insufficient". Picking the two HARP units, which happen to show the largest losses (-0.198, -0.112), is a post-hoc subset (X75 sensitivity (c), "by data kind"). They cannot be labelled registered.
- X112 (registered, whale side): one feasible unit, DCPP-A_01n. Page-local -0.127. Warm-up G2 - D2p = **-0.030**, which *fails* the pre-registered W2 margin (>= -0.02). The verdict was "not judged" because n = 1, but the manuscript omits the number entirely. It also writes "two pages of warm-up stayed within 0.03 of the streaming trigger on all our call data" and the abstract says "restores the recall (within 0.02)". The X112 unit contradicts "within 0.02", and -0.030 is "within 0.03" only at the boundary.

C3. **X112b's "6 of 6" carries little weight.**
- Four of six files have streaming recall 0.02-0.12, so the detector essentially fails there.
- Three of the six page-local deficits are -0.006, -0.007 and -0.008.
- In the same table the warm-up *exceeds* the streaming reference by +0.135 on CINMS18B. Since warm-up approximates streaming, this shows that file-level selection noise is an order of magnitude larger than the claimed effects.
- The six files come from three deployments and are not independent.

Report it as anecdotal, or drop it from the abstract.

C4. **Earthquake evidence is at operating points far from S1.**
- Ridgecrest (X26/X43): held-out recall is about 0.33 at 2x the true-event bytes (about 9.5 % of raw), not recall 0.95. The abstract's "recall within 0.014 of the streaming trigger" is measured at recall 0.33.
- Page-local recursive STA/LTA loses -0.014 (-0.025 to -0.001) at 2x and -0.025 (-0.041 to -0.017) in the +-64-sample auxiliary match (X43). The CI excludes 0 in both, so the loss is small but systematic, at every station.
- Table II lists only "running mean: no loss". The text calls the STA/LTA "windowed" (X43 does not say windowed; please reconcile: main_sensj says a windowed STA/LTA with 256-sample LTA, X43 appears to be the recursive one).

C5. **The ratio metric is noisy and inconsistently aggregated.**
- SM15's 1.033 for page-local is an *arithmetic* mean of per-file ratios 1.66 / 0.95 / 0.38 / 1.17 / 1.00; the geometric mean is 0.93.
- X112 uses the *geometric* mean (0.984).
- Iliamna 0.979 is the arithmetic mean of 0.87 / 1.01 / 1.06, and the warm-up L* ratio of 0.933 is built from 0.54 / 1.26 / 1.00 (one station has 3 picks).

When a warm-up that is supposed to match streaming ends up at 0.54x and 1.26x on individual stations, a pooled "within 3 %" says nothing about S1 (delta = 0.05). Report per-unit ratios with CIs, use one aggregation, and drop "bytes within 3 %" from the abstract.

C6. **Hydrophone earthquakes: say what the data say.** The paper's opening example is hydrophone earthquakes (MERMAID). Its own registered test shows that an amplitude first stage cannot detect catalog earthquakes on these hydrophones within any link budget (recall 0.006 at 10x). "Only not contradicted" is too generous: the test has no power, and the use case in the first paragraph is not supported. Either drop MERMAID-earthquakes as the lead example or add a detector that works on hydrophones (band-limited, T-phase envelope; see Top-5 #4). Shelf HARPs at about 50-800 m with ship noise are also not representative of a MERMAID at 1,500 m in the SOFAR channel, where T-phase SNR is much higher. Discuss the representativeness of the data.

C7. **The finite-window baseline contradicts the in-domain data.** X109's 1.67x penalty is on seven "design signals", including ECG, NSTDB-ECG and EEG with injected events: synthetic and out of the stated geophysical domain. On the in-domain data FW2 was *equal or better*: 1.029 (Iliamna), 0.870 (SM15 HARP), **0.851** (X112 HARP, registered). Section VI.D's conclusion ("short memory costs bytes") is not supported in C1, and these in-domain results must be reported. The finite window is also exactly query-independent with no schedule, so this matters for the main claim.

C8. **The consistency experiment (X111) has three problems.**
- (a) E2 is run at L = 2, T_s = 8,192, while L* = 12. The abstract and Section VI.C do not say this. A reader assumes the criticized continuous warm-up is the properly sized one.
- (b) The reference is "deep pages" (W = L+32). The schedule's distance from that reference is not reported, and per B4 it is large.
- (c) "Changed relative to deep pages" is called "changed with the query plan" in the abstract. Report the plan-to-plan variability itself.

E1 at L* is misquoted (see section 3 below). E1c (exploratory) shows that for STA/LTA up to 13.3 % of *whole events* appear in one answer only at L*, failing the authors' own < 10 % prediction. The text says "most differences are moved event boundaries", which holds only for the running mean.

C9. **No figures.** There is no recall-versus-bytes curve, no diagram of the slot schedule, and no per-unit scatter. A 5-page IoT-J draft with two tables and zero figures will be read as preliminary.

C10. **Statistics.** Many tests have n = 3-7 units, and several verdicts are "not judged". The abstract nonetheless uses universal language ("in every file", "restores"). Give effect sizes with CIs throughout, and state the unit of independence (site, deployment, file).

### D. Implementation

D1. The hardware section is honestly positioned as "not binding in C1". That raises the question of why it is in the paper. If it stays, keep it to one paragraph plus the bit-exactness result, which does support S5 reproducibility. The red placeholders (X103 clock-gated power, X105 RV32IM baseline) do not weaken the method claim, because the paper itself says energy does not bind. Submitting with placeholders would be desk-rejected, though, and the energy numbers in VI.F rest partly on "post-layout estimate, assuming clock gating", which X103 is supposed to provide. Fill them in or delete the sentences that depend on them.

D2. The board tested L = 2 on 3 slots. The design rule needs L* = 12 at T_s = 8,192. With m = 3 that gives s = 6, so q+18 reads and 18 slots of history per run. Show that the datapath supports it, or state the limit.

D3. There is no data/code availability statement. IoT-J now expects one, and your whole case rests on reproducibility.

### E. Minor

- Abstract: "by up to 0.20 recall" comes from X75, but the sentence talks about "every file we could score", which refers to X112b (max 0.135). Do not merge the two.
- Table II "HARP, 8 new files, 39 events": only 4 files (35 events) had >= 3 truth and entered the ratio.
- Section VI.F energy: "13 reads ... at most 0.4 mJ" implies about 31 uJ/read. "0.2-0.3 % of 74 J for 12,656 reads" implies at most about 17.5 uJ/read (12,656 x 31 uJ = 0.39 J = 0.53 %). Use one per-read figure. The 13-read figure also leaves out compute energy (13 x 72.7 uJ in firmware, about 0.95 mJ).
- "Spearman rho = 0.95 over nine structures": correct, but say it is for the running mean at L = 2 only.
- Proposition C: "the 15 samples before page c(j)" assumes a 16-tap FIR. Make the FIR length a symbol.
- "Q.16" is ambiguous (Q16.16? Q1.15?). Define it.
- Keywords: "in-storage processing" is fine. Add "computational storage" and "stream processing" if you reframe.
- The title is long. "Re-triggering the archive" is good; the rest can be shorter.

---

## 1. Recommendation (first round, IoT-J)

| Outcome | Probability |
|---|---|
| Reject (incl. reject-and-resubmit) | 0.50 |
| Major revision | 0.42 |
| Minor revision | 0.07 |
| Accept | 0.01 |

My own recommendation: **Major revision, leaning reject**. The application is attractive and the honesty is a strength. But the method's novelty is small (C is an epoch-aligned hopping window, P is CFAR masking, A is a geometric decay bound). The C1 deployment removes the constraint (reads) that makes the design question non-trivial. And the call evidence behind Proposition A is either post hoc or failed its own margin. With the sketch omitted and the whale numbers misreported, a second reviewer who reads the result files closely would push to reject.

## 2. Five most serious problems, ranked, with one-day fixes

**#1. The necessity argument is false: write-time theta-independent sketches exist, and the authors' own data show they work (A5).**
- Fix (about half a day, no new data): restore the sketch (Sa, 17 values; Sp, 147 values) as a third start in Section IV and Table I, with its write cost (multiplications per sample, values per page) and its X60/X57 results. Replace "the only design freedom left is where each page's recursion starts" with "given no write-time state, ...", or better, with a write-versus-read break-even: queries per written page (X64b: 0.19). This also strengthens the paper: it becomes a design space (write-time sketch / page-local / fixed-start warm-up) with a rule for choosing.
- Feasible: yes, entirely from existing results.

**#2. S5 is unmotivated, and the consistency experiment is a strawman (A3, B4, C8).**
- Fix (about one day with existing x111 code and the Ridgecrest picks):
  - (a) Rerun E2 at L = L* (12) for the continuous warm-up.
  - (b) Report three quantities for both continuous and schedule: plan-to-plan trigger variability, distance from the deep reference, and **network trigger recall/precision against the 9,891 analyst picks** (associate 3-of-6 triggers with picks within +-5 s).
  - If the schedule's network accuracy equals the continuous warm-up's while its plan variance is 0, S5 is justified operationally. If query dependence does not change accuracy, demote S5 to an auditing/caching property and say so.
- Feasible: yes. The x111 harness and truth exist, and the main cost is about 7 structures x 20 plans x 2 policies of compute.

**#3. The call evidence for Proposition A is post hoc or failed, and it is misreported (C2, C3).**
- Fix (a few hours, text only):
  - Relabel the X75 two-unit row as a post-hoc subset of a "not judged" registered test.
  - Report X112 DCPP-A_01n (-0.127 page-local, **-0.030** warm-up, below the -0.02 margin).
  - Move X112b to an exploratory sentence with the +0.135 warm-up excess as a noise indicator.
  - Change "within 0.02" in the abstract to the actual range (-0.030 to +0.000 across registered units).
  - Lead the call evidence with what is strong: the bird-call registered tests (X98 -0.191, all six units; NBM -0.073, all folds), and X77 as pooled descriptive (-0.054, 16/20).
- If one more day is available: run the X75 pipeline with file-level held-out on all public DCLDE 2015 LF files not yet used, with a pre-registered, lower inclusion threshold (e.g., D2p >= 0.15) fixed before running. Whether this is feasible depends on download size (the HARP LF set is large).

**#4. The headline use case (hydrophone earthquakes, MERMAID) is not demonstrated (C6, A7).**
- Fix (one day, partly feasible): add a T-phase-appropriate front end on the existing HARP files. Use a band envelope at 3-10 Hz with long STA (5-20 s) and LTA (100+ s), which is still a recursive STA/LTA and already in theta, and rerun SM15/X112-E with the same truth.
  - If recall at 10x rises above about 0.3, you have the use case, and P can be tested with power.
  - If not, state plainly that hydrophone earthquakes are out of reach for amplitude first stages and change the lead example to seismometer stations (PASSCAL polar), where Ridgecrest/Iliamna apply.
- Also add the one-table "fixed pre-deployment theta versus query-time theta" comparison (A7) on Ridgecrest. It uses existing curves and takes a few hours.
- Feasible: the reframing and the A7 table are; the T-phase detector is feasible but its outcome is uncertain.

**#5. The earthquake S1 claims rest on noisy, inconsistently aggregated ratios at operating points far from R* (C4, C5, C7).**
- Fix (half a day, existing CSVs):
  - Recompute every byte ratio with the geometric mean, per unit, with a bootstrap or t CI.
  - State the Ridgecrest operating point (recall about 0.33 at 2x).
  - Report the page-local STA/LTA loss (-0.014 / -0.025, CI excluding 0).
  - Report FW2 on in-domain data (0.85-1.03).
  - Remove "bytes within 3 %" from the abstract unless the CI supports |log ratio| < log 1.05.
- Feasible: yes, from results/*.csv.gz.

(Outside the top five but quick: fill the hardware placeholders or delete dependent sentences, add 2-3 figures, add a data/code availability statement.)

## 3. Numbers that do not match the cited files, and unsupported claims

| Location | Text says | Result file says | Verdict |
|---|---|---|---|
| Sec. VI.C; Sec. VII "agreed on 59-64 %" | "Warming up to L* still left 36-41 % of pages different" | X111 E1 at L = L*: RM T_s=512 3.8-4.0 %; RM 2,048 20.4-21.0 %; RM 8,192 25.3-25.5 %; SL 512 6.5-8.5 %; SL 2,048 29.5-33.5 %; SL 8,192 36.3-40.6 % | **Wrong**: 36-41 % is only the STA/LTA family at T_s = 8,192. At T_s = 8,192: 25-41 %; overall max 40.6 % (the E1b verdict quotes max = 40.61 %). Agreement is 59-75 % at T_s = 8,192, not 59-64 %. |
| Abstract; Sec. VII "within 0.03 on all our call data"; Table II | Warm-up restores recall "within 0.02" | X112 registered whale unit: G2 - D2p = -0.030 (fails the W2 margin of -0.02) | **Omitted contradicting result** |
| Table II "HARP blue whale, 2 units (registered)" | registered | X75 primary verdict "not judged: power insufficient"; the 2 HARP units are a by-kind subset | **Status misreported** |
| Sec. VI first sentence | all tests registered before scoring | SM13c exploratory (window changed); X77 exploratory, already seen; X111 E1c post hoc; X112b exploratory | **False as a blanket statement** |
| Table II Ridgecrest "(registered)" | registered | X26/X43 files do not state registration | Unverified, probably wrong |
| Abstract "recall within 0.014 ... 9,891 picks" | implies S1-level equivalence | X43: at recall ~0.33-0.35 (2x budget); STA/LTA page-local -0.014 (-0.025 to -0.001), auxiliary -0.025 (-0.041 to -0.017) | Number right, interpretation overstated; the loss is systematic |
| Abstract "bytes within 3 % on VT events"; Table II 0.979 / 0.933 | | SM13c: per station R2w 0.87 / 1.01 / 1.06; GLs 0.54 / 1.26 / 1.00; arithmetic mean | Matches as a mean, but the spread makes the S1 statement unsupported |
| Table II SM15 "bytes 1.033x" | | SM15: arithmetic mean of 1.66 / 0.95 / 0.38 / 1.17 / 1.00 (geometric mean 0.93) | Matches the file, but uses a different aggregation from X112 (geometric) |
| Table II "8 new files, 39 events" | | X112: 39 truth overall, only 4 files (35 events) with >= 3 truth entered the ratio | Imprecise |
| Sec. VI.B / abstract "below streaming in every file ... (by up to 0.20)" | | X112b max deficit -0.135; the 0.198 is X75 | Merged sources |
| Sec. VI.B "two pages of warm-up no lower than -0.001 in six of six" | | X112b: correct (min -0.001), but G2 exceeds D2p by +0.135 on one file | Correct, but hides that noise is much larger than the effect |
| Sec. VI.C E2 | "4.6-6.2 %, mean 5.2 %, seven structures, 20 plans" | X111 E2: 4.64-6.24 %, mean 5.21 % | Matches, but **L = 2 at T_s = 8,192 (L* = 12) is not stated**; the reference is deep pages, not plan-to-plan |
| Sec. VI.C "most differences are moved event boundaries" | | X111 E1c: true for RM (5.6 % of events versus 25 % of pages); for SL up to 13.3 % of whole events at L* (prediction < 10 % failed) | Only partly supported |
| Sec. VI.D finite window 1.67x / 4.42x / 0.99x | | X109: 1.674, worst 4.42, G2 0.990; FW2 missing on one signal | Matches, but on out-of-domain synthetic signals; in-domain FW2 = 1.029 / 0.870 / 0.851 (SM13c / SM15 / X112) is **not reported** and contradicts the conclusion |
| Sec. VI.B X75 numbers -0.198 / -0.112; warm-up -0.019 / -0.007 | | X75: 0.393-0.195 = 0.198; 0.372-0.260 = 0.112; 0.375-0.393 = -0.018; 0.365-0.372 = -0.007 | Match (-0.019 versus -0.018 is rounding) |
| Sec. VI.B X77 -0.054 (-0.087 to -0.020), 16/20 | | X77: same | Matches; X77 is labelled exploratory and that label should appear in the text |
| Sec. VII "STA/LTA lost 0.12 at L = 2 on design signals" | | ARGUMENT 16.6 (X93): L = 2 -0.12 | Matches |
| Sec. VI.F flash energy | 0.2-0.3 % for 12,656 reads; 13 reads <= 0.4 mJ | The two imply different per-read energies (<= 17.5 versus 31 uJ) | Internal inconsistency |
| Sec. IV "state cannot be stored for parameters not yet chosen" | | X60: stored 17-value theta-independent sketch +0.027 (comparable to lookback); ARGUMENT 16: "not unstorable, storing costs per write" | **Contradicted by own results** |
| Sec. VI.A/abstract "earthquakes at seismic stations satisfy this" | | X75 predictors of loss (density, length per page) not supported | The mechanism in P is not independently validated |

Not verified (no file in the list): the hardware numbers (5,528 LUT, 284/284, 4,678 pages, 6,506/6,079 cycles, 1.58 mm2), the bird-call "+0.026" lookback number in Table II, "5-47 % of raw" (ARGUMENT 35 states it, but X112.md lists no raw sizes).

## 4. Novelty and framing

**Is the novelty sufficient for IoT-J?** Not as currently framed. A knowledgeable reader will distill the technical content into three points:

- (i) Initializing a recursive normalizer from a window that contains the target masks the target. This is CFAR masking (1983).
- (ii) Warm-up long enough to decay the initial condition. This is textbook burn-in or backcasting.
- (iii) Aligning warm-up blocks to a fixed epoch gives start-independent results. This is the standard epoch-aligned hopping window of stream processing, and overlap-save with fixed alignment.

The proofs are a few lines each. The hardware is admitted to be non-binding. What *is* new and interesting for IoT-J is the systems question itself. Query-time re-triggering of an archive on a node behind a thin link, before retrieval, has not been studied as a service, with its own SLOs (accuracy versus streaming, link fit, cross-query consistency).

**Framing that would be stronger:**

1. **Frame it as a systems/service paper, "archive re-triggering as an IoT service for telemetry-poor nodes".** The contribution is the service model (query = stream, interval, theta; output = event list; SLOs S1/S2/S5), a design space with three points (write-time theta-independent sketch, page-local, epoch-aligned warm-up), and a cost model that picks among them from deployment parameters (sample rate, queries per written page, link budget, read-disturb budget). Present the propositions as design rules, not theorems.
2. **Make the end-to-end value measurable.** Show that query-time theta beats the pre-deployment theta (A7), that the event list fits the actual Iridium/modem budget (A6), and that consistency improves network-level detection against ground truth (Top-5 #2). These three numbers are what an IoT-J reader wants. The page-start study is then the enabling mechanism, not the headline.
3. **Choose the deployment where the design question bites.** If reads truly are free in C1, the start question is minor there. Either show a C1 constraint that makes reads matter (read disturb on long-lived NAND, flash power-up costs on a duty-cycled float, scan time within a surfacing window), or make the main domain the faster streams (1 kHz vibration, acoustic monitoring) where a scan costs 2-9 % of the budget. Keep floats as motivation.
4. **Credit and contrast the stream-processing literature** (epoch-aligned windows, deterministic replay) and position S5 as bringing deterministic-window semantics to read-path processing on flash. That is a fair, modest, defensible claim.
5. **Keep the honesty, but move failed-prediction narratives into a short "what did not work" subsection.** The discussion currently reads like a lab notebook.

If the authors do 1-4, the paper becomes a credible IoT-J major-revision candidate. Without them, it is closer to a workshop paper or a letter (e.g., IEEE Sensors Letters / IEEE Embedded Systems Letters) on start policies for recursive triggers over paged archives.
