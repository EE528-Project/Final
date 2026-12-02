# Review: "Adaptive Event Detection on Archived Flash Pages: Why Page-Level Normalization Fails, Three Exogenous Starts, and a Read-Path Datapath"

Reviewer profile: IEEE Sensors Journal, with a focus on sensor systems, low-power sensor nodes, embedded sensing hardware and event detection.
Material reviewed: main_sensj.pdf (10 pp.), supplement.pdf (3 pp.). I spot-checked the numbers against the authors' repository (results/X32, X55, X62, X64, X64b, X80, X81, X91, X93, X94, X95, X97, X98, board_v3/X38, X45; hw/vivado/reports_v4, reports_ooc_*; hw/asic/reports/par, fold).

---

## 1. Summary

The setting is a recorder that archives raw samples (24 kHz audio, 10 h/night, 421,875 pages of 4 KB) in NAND and answers host queries on the node. The detector configuration is chosen at query time (R1), a page's answer must not depend on which query contains it (R2), and extra page reads cost energy (R3). The detector is a recursive running-mean (baseline b, scale s) threshold detector, plus a recursive STA/LTA variant, and it has to be started somewhere on a page-granular read path.

The paper makes three claims:

1. **Page-level normalization fails.** Starting the recursion from the page's own mean and MAD ("endogenous" start) lets the page's events raise their own threshold. On BirdVox-full-night (one night, six units) the final test X98 uses 1,800 fresh segments with output bytes matched at 10x the true-event bytes. Page-local detection recalls 0.200 against 0.391 for a page-scoped stateful reference (difference -0.191, 95 % t interval -0.248 to -0.135, all six units lower). Supporting evidence: two earlier tests (X55, X62), a chance baseline (X91), mask controls (X66, X82), a self-censored start (X97) and recursive STA/LTA (X93).
2. **Three exogenous starts compared.** These are a stored 17-value write-time sketch, a converged warm-up, and L-page lookback. Lookback with L = 2 beats the sketch by 0.045 (0.012 to 0.078) and lies +0.026 (-0.006 to +0.057) from the reference. A warm-up is "exact in practice" and cheap per query.
3. **A read-path datapath** with register-loaded start state, a keep bit, a 4 KB replay buffer with reversed replay, staggered state slots and an STA/LTA lane. It is bit-exact in RTL and on an Artix-7 board with a flash emulator, and has sky130 post-layout estimates. Against a *static bound* for an optimized Cortex-M4, it scans a night 5-11x faster at 104 MHz QSPI, at similar energy *if* clock gating were implemented (it is not). Energy limits every design to about one rescan a day.

The authors are commendably candid about limitations. Many failed and inconclusive tests are reported, and most caveats are stated in the text. The candour does not remove the core problems: the practical significance of the start problem is weak, the system and hardware evidence is mostly modelled, and the detection evidence rests on one night of one data set with a weak detector.

---

## 2. Fit and significance for IEEE Sensors Journal; closest prior work

**Fit: borderline.** The topic (on-node event detection for archival acoustic/seismic sensor nodes, flash-resident data, and an accelerator) is within scope. However:

- No sensor node is built or measured. The node of Section III is a datasheet model. The BirdVox units are not battery nodes ("power supply not specified"). The hardware runs on an FPGA with a BRAM flash emulator, no microphone or ADC front-end, and no real NAND.
- Most of the paper is about the statistical semantics of starting a recursion (Sections IV-VI). Sensors J readers will see that part as signal-processing methodology rather than sensor-system engineering.
- The hardware contribution delivers latency only. It brings no energy gain and no throughput gain (Section III: "the gain is latency within a host session, not energy or throughput"), and the authors have "no measured session lengths". For a journal about low-power sensor systems, that is a weak headline.

**Significance: limited as currently argued.** That restarting an adaptive threshold from statistics that contain the target masks the target is the CFAR masking effect, as the authors note [4], [20], [21]. The equivalent effect in seismology is handled by freezing the LTA [22]. So the main empirical finding, page-local normalization loses and preceding context fixes it, is expected. Its novelty rests on the read-path framing (R1/R2/R3). The paper's own analysis then undercuts the practical importance of that framing (Major 1).

**Closest prior work:**

- **CFAR target masking and remedies:** Rohling [4], Gandhi and Kassam [20], Gurakan et al. [21]. These are the direct conceptual antecedents of the endogenous-start loss and of censoring.
- **STA/LTA trigger practice** (Trnkoczy [22]), including freezing the LTA during triggers.
- **Archival/storage-centric sensor networks and flash storage on sensor nodes:** TSAR [1], StonesDB [2], Capsule/Mathur et al. [10], MicroHash/FlashDB/Antelope [5]-[7], embedded time-series stores [8], [9].
- **Computational storage on the read path:** Active Flash [11], Summarizer [12], INSIDER [13], Biscuit [14]. These are data-centre systems, so they are only loosely comparable.
- **Initialization of recursive/exponential-smoothing filters and blocked recursions:** Hyndman et al. [25] (backcasting), Nehab et al. [18], Belletti et al. [19] (padding horizon). Lookback is essentially the padding-horizon idea applied per page.
- **Bioacoustic normalization:** PCEN [23] is cited. The paper omits the work most relevant to this data set: Lostanlen et al., "Per-channel energy normalization: why and how" (IEEE SPL 2019), and the BirdVox detection pipeline (BirdVoxDetect; Lostanlen et al., PLoS ONE 2019). Both discuss the time constants of adaptive normalization on exactly these flight-call recordings. Commodity acoustic loggers with on-board detection (e.g., AudioMoth) are also the natural system baseline for a Sensors J audience and are not discussed.

---

## 3. Major issues (most severe first)

### M1. The start problem is largely avoidable within the paper's own workload; page-level normalization looks like a straw man

**What.**
- **Full-night scans.** The paper's central workload is a re-configured query that "rescans the night" (Section III). A stateful run from page 0 is exact for such a scan, with zero extra reads and no start problem at all.
- **Short queries.** The paper itself finds that a converged warm-up is "exact in practice" in Q.16 (Observation 1, X32) and cheap. A one-page query costs 649.3 uJ to convergence against 248.9 uJ (L = 2) and 236.4 uJ (page-local), all negligible against a 74 J daily budget. The paper concludes that "a bounded read count therefore matters only when reads are expensive or many short queries arrive". No such query mix is measured or even specified ("argued, not measured", Section IX).
- **Who uses page-level normalization?** The failing baseline is not shown to be used by any deployed system. No prior system on archived sensor pages is cited that restarts a detector from per-page statistics. Section II itself states that "none runs an adaptive detector configured at query time over archived pages."

**Why it matters.** The paper's lead contribution is the demonstration that a baseline fails. If that baseline is not current practice, and the obvious alternatives (stateful scan, warm-up) are cheap and exact, then the result is not significant. The three-start "design guide" then reduces to a choice among options whose energy differences are a few hundred microjoules per query. The remaining distinguishing property of lookback is "same answer in every query by construction" (R2). The value of that property is asserted (hosts "merge, cache and re-issue queries"), not demonstrated with any host-side scenario in which warm-up non-determinism actually causes harm.

**Revision.**
1. Show that page-local or per-block normalization is used in practice: per-file or per-clip normalization in bioacoustic pipelines, per-block statistics in flash-indexed sensor stores, or per-request state in computational storage. Cite it, or reframe the paper away from "Why page-level normalization fails".
2. Specify a concrete query mix (e.g., the host fetches N short intervals around detections from a neighbour node, or a threshold sweep on 1-min windows). Quantify for it the cost of stateful scan, warm-up, lookback and sketch: energy, reads and latency. Show a regime where the choice matters at the scale of the daily budget.
3. Demonstrate the R2 harm concretely: e.g., cache-merge inconsistencies under warm-up at Ts = 8192, where convergence was "not within 32 pages".
4. Consider elevating "stateful full scan" to an explicit baseline in Tables II/III and in the design guide.

### M2. The system and hardware claims are model-based, depend on unimplemented features, and the accelerator's value proposition is weak for a low-power node

**What.**
1. **The speed baseline is not measured.** It is a *static instruction-timing bound* for an optimized Cortex-M4 at 64 MHz (Table I note: "not measured"). Compiled C needs 156-199 k cycles, i.e., 2.4-3.1 ms per page, so the bound is 2.6x optimistic for the MCU. Even so, the reasonable alternative of a faster MCU is not considered: a Cortex-M7 or M33 at several hundred MHz with DSP extensions would bring firmware close to the flash read time without a custom block.
2. **The headline 5-11x depends on three things that are not built.**
   - *104 MHz quad SPI.* The SoC's implemented QSPI read port (supplement X88) takes 16,468 clocks per page at 50 MHz, about 329 us. That is the 32 MHz-class figure, where the paper's own speed-up is only 3-5x. The board reads a BRAM flash emulator (64 RAMB36 in flash_emu, reports_v4), not a NAND part.
   - *Overlap of the next page's transfer with the replay passes.* Section IX states that "our single-buffer board does not show" this.
   - *Clock gating while waiting.* Without it, a page costs 9.7-24.6 uJ, which is more than the Cortex-M4 bound at slow reads.
3. **End to end, the radio dominates.** Sending the detected events takes 2.6 min per night, longer than the 0.9-1.4 min accelerated scan (Section III). The delivered-report speed-up over the M4 bound is therefore about 6.7-10.3 / 2.6 = 2.6-4x, not 5-11x. The abstract reports the latter.
4. **Power and leakage.** Active power is 76.0 mW at 50 MHz. 79 % of it (60.4 mW) is activity-independent clock tree, flip-flop and SRAM-macro power, because there is no clock gating. That is high next to the whole node's power envelope. The post-layout report (hw/asic/reports/par/power_vcd.txt) also lists about 40 uW of leakage, almost all in the SRAM macro model. Always on, that is about 3.5 J/day, roughly 5 % of the 74 J budget and of the same order as typical node sleep power. Power gating is not discussed.
5. **Cross-technology energy comparison.** Sky130 (130 nm, compiler SRAM model, PDN not sign-off clean: 521 VDD-VSS shorts at the macro straps in psm_shorts_count.txt) is compared against a datasheet energy per cycle of a commercial MCU in a different process. The "similar energy" conclusion is therefore weak in both directions. The 45 nm per-operation figure is a lower bound, as stated.
6. **The energy budget is implausible for the stated workload, and the "one rescan a day" conclusion depends on it.**
   - 74 J/day for a node that records 24 kHz audio for 10 h means an average of about 2 mW during recording *for everything*. Flash writes alone take 0.56 mW (20.3 J/night).
   - Sensing (microphone, ADC, MCU servicing 24 kHz DMA and flash programming) is excluded. Commodity acoustic recorders draw on the order of tens of mW while recording.
   - With a realistic battery sized for the recording, rescan energy becomes a small share and the energy limit on rescans changes.
   - Either justify the 27 kJ/yr budget with a component-level recording power budget, or present the rescan analysis as a sensitivity over the budget.
7. **Board measurements.** The only measured datapath energy is FPGA core energy above an active baseline (3.18 vs 3.15 uJ per page). It says nothing about the ASIC figures used in Table I. BirdVox pages were never run on the board. The board bit-exactness set is dominated by ECG: 41 of 74 trials, 2,624 of 4,678 pages and 21,233 of 24,208 events in X38/X45.

**Why it matters.** For Sensors J, the claims about the hardware's benefit to a node must rest on measured or at least consistently modelled system behaviour. Currently the benefit is latency only, the latency need is unmeasured, the gain shrinks to 2.6-4x end to end, and it relies on three unimplemented features.

**Revision.**
- Measure the Cortex-M4 baseline (or an M7/M33) on hardware running the same detector and report cycles and energy. Replace the static bound or put the measurement next to it.
- Report end-to-end report latency, including the radio, in the abstract and conclusion.
- Implement or at least simulate double-buffered transfer overlap and a 104 MHz-class QSPI port, or restrict the headline claims to what is built (about 25 MHz SCK, single buffer).
- Implement clock gating in the sky130 flow, which OpenROAD supports, and report gated power and leakage. Add power gating or state its cost.
- Provide a component-level recording power budget and a sensitivity analysis of the energy conclusions over the battery budget.
- Ideally, build or emulate the node with a real serial NAND and microphone front-end and measure energy per page read and per query.

### M3. The detection evidence is narrow, at a weak operating point, and partly unexplained

**What.**
1. **One night of one data set.** All confirmatory evidence for the loss comes from BirdVox-full-night: one night, six units, n = 6 for every interval and test. Sign-flip p = 0.031 is the minimum attainable value. Fresh segments protect against segment overfitting only, as the authors note. Outside BirdVox:
   - X57: not testable.
   - X67: not evaluable.
   - X68: not testable.
   - X72: inconclusive.
   - X75: not judged (7 of 16 units feasible).
   - The pooled -0.054 over 20 units is post hoc.
2. **The detector is weak.** Held-out recall is 0.2-0.4 and precision 0.03-0.06 at 10x true-event bytes. A first test at 2x was at floor for every detector, and the 10x operating point was chosen after that on the same recordings. Differences between start variants in such a regime may not carry over to a detector anyone would deploy. (State-of-the-art flight-call detectors on this data set use PCEN and CNNs.)
3. **Lookback consistently *exceeds* the "exact" stateful reference:** +0.026 in X98, +0.046 in X55 (Table II), +0.04 in X62. Lookback beats the reference in 5 of 6 units in X98. This sits uneasily with the framing that lookback "converges to the state" and with R6 (accuracy = agreement with the stateful detector). The paper's own remark explains it: lookback forgets a strong event before page j-L that the stateful scale remembers. Lookback is then a different, shorter-memory detector, and the mechanism is not exogeneity alone. This needs analysis. Also report how often the two lookback/stateful selections pick different Ts.
4. **On the better detector, lookback does not recover the loss.** For recursive STA/LTA (stateful recall 0.52 vs 0.41 for the running mean), L = 2 leaves -0.12 (-0.34 to +0.10), consistent with Ts = 8192 being selected (X93). This is the detector the datapath's STA/LTA lane was added for. The design guide should state that lookback needs L >> Ts/P, which here means the keep-bit path at q(L+1) reads, not the slots.
5. **Multiplicity and "registration".**
   - The ledger lists about 40 confirmatory and smoke tests run within about three days on overlapping data, with design decisions in between.
   - No multiplicity correction is applied.
   - The rules were committed to a private repository, so the registration is unverifiable, as the authors concede.
   - Much of the main text is spent on registration status and verdicts, at the expense of the engineering content.
   - Code and data are promised only "with the final version".

**Revision.**
- Add at least one independent natural data set where the detector is feasible and the loss is confirmed. Alternatively, use a stronger front-end, e.g., a band-energy or PCEN-normalized detector, so recall at reasonable budgets is meaningful.
- Report standard detection metrics across thresholds (PR curves or AUC per unit) alongside recall at a byte budget.
- Explain why lookback exceeds the reference, and test whether a stateful detector with matched effective memory closes the gap.
- Move registration bookkeeping to the supplement, make code, trial lists and segment seeds available to reviewers now, and use a public, time-stamped registry for any further tests.

### M4. Clarity and structure are below the journal's standard for accessibility

**What.**
- The manuscript reads as an experiment ledger. Almost every sentence carries a point estimate, an interval and a test ID (X55, X62, X66, X81, X82, X91, X93, X97, X98).
- The six requirements R1-R6 are defined in two places.
- Observations and propositions are labelled "derived after the experiments".
- The contributions mix evidence, design guidance and hardware.
- The abstract is about 267 words and dense with numbers, beyond the usual 250-word IEEE limit.
- The title has three clauses.
- There is no figure showing the mechanism. A time trace of y, b and the page-local vs. stateful threshold k C s around a call at a page boundary would let the reader understand the problem in seconds.
- Fig. 2 is a block sketch, not a microarchitecture diagram. It does not show the pipeline stages, slot state registers, buffer addressing or the timing of passes 1-3.

**Revision.**
- Rewrite around one claim per section.
- Keep a single headline number per claim in the main text and move the rest to tables and the supplement.
- Add a mechanism figure and a proper datapath microarchitecture figure with a pass-level timing diagram per page.
- Shorten the title, e.g., "Starting Adaptive Detectors on Archived Flash Pages: Evidence and a Read-Path Datapath".

### M5. The theory section adds little and partly misleads about its own relevance

**What.**
- **Observation 1** (an IIR recursion cannot be reproduced exactly from a bounded window) is elementary. It is then immediately set aside by the finding that Q.16 decisions coalesce.
- **Proposition 2** is a standard contraction bound.
- **Proposition 3** proves a miss "however strong" only for event shares rho >= about 0.51 (Ts = 8192, k = 3) and never for Ts <= 2048. A flight call fills about 0.06 of a page, so the proven regime does not apply to the main data. The authors acknowledge this ("a finite-strength regime that Proposition 3 does not size").
- **The rho\* check** for STA/LTA failed 0 of 12 before a post hoc kappa correction.

**Revision.** Compress Section IV to a half-column statement of the mechanism and the lookback contraction rate e^{-LP/Ts}, which is the practically useful design rule for choosing L. Move the propositions and checks to the supplement.

### M6. Number consistency and traceability

I checked the main numbers against the repository. Most agree (X55, X62, X81, X91, X93, X97, X98; Table I arithmetic; v4 utilization and WNS; sky130 slack, area and power). The following need correction or explanation:

1. **Table III and Section VI: lookback's extra energy.** Lookback L = 2 costs "25.1 uJ per one-page query" extra (X64b: 25.08). Yet the one-page query energies are 236.4 uJ (page-local) and 248.9 uJ (L = 2), a difference of only 12.5 uJ. The cause is that these are geometric means over the design signals and include per-detector radio payloads (X64). The table invites a reader to subtract and get a contradiction, so state this explicitly.
2. **Section III and Section VII: "2.6-11 times".** The text says the M4 bound is "2.6-11 times the time of a quad-SPI page read". From Table I, 0.95 ms / 0.376 ms = 2.5 at the slow end. Check the rounding or the pairing.
3. **Section VIII: "1.20 times the bytes (0.98-1.48 over the seven signals)".** 0.98-1.48 is the 95 % t interval (X62: 1.201 (0.98-1.48)). The per-signal range is 0.98-1.85 (Noise+inj 9.83/5.32). Label it correctly. Also, the two ECG sets are non-discriminating (all detectors about 44.9 bytes per true-event byte), so the effect comes from the five injected-noise signals.
4. **Table IV mixes stages.** The out-of-context LUT counts (3,708 / 4,447 / 4,876 / 5,515; folded 3,838; STA/LTA 5,733) are post-synthesis (util_synth.rpt). The quoted slack is post-route, and the in-context v4 count (5,528) is post-implementation. Post-route OOC LUTs are about 150 lower (e.g., 3,562-3,566 for m = 1; 4,717 for m = 3; 5,579-5,581 with STA/LTA). As printed, "in context, all modes 5,528" is smaller than "out of context, m = 3 with STA/LTA 5,733", which looks paradoxical. State the stage or use post-route numbers throughout.
5. **RTL vs board event counts** for the same 74 trials: 23,729 / 23,826 in RTL against 24,110 / 24,208 on the board. Both are claimed bit-exact. The repository shows that RTL used the first 63 pages and the board 64 (X38a vs X38b). State this.
6. **The warm-up "gives the whole-log decisions".** X32 measures agreement with a 64-page reference on the design signals at a single knob (2.25), not with the whole log and not on flight calls. The 649.3 uJ warm-up energy uses an unstated W. State W per signal and rephrase "whole-log" to "64-page reference".
7. **W ranges stated inconsistently.** The Introduction and the Table II note give "2 to more than 32", Observation 1 gives "4 at Ts = 512", and Table III gives "up to 4, 16, more than 32". The 2 applies only to Tb = Ts = 512. Harmonize.
8. **Introduction: 15.3 % and 71.8 % page disagreement.** These come from an analysis (X21) that is not in the supplement ledger. Another analysis in the repository (X6) gives different values for apparently similar configurations: D2 with FIR history disagrees on 16.4 % of pages, and STA/LTA D3 on 53.5 %. Define the metric, configuration and source precisely, or drop the numbers.
9. **X62 "a loss of 38 %".** 0.125 / 0.337 = 37 %. This is trivial, but the paper elsewhere uses unrounded values.
10. **Table II mixes references.** It combines the events-across-pages reference (registered columns) and the page-scoped reference (other columns). The 0.024 gap between the two references is of the same size as several of the differences being interpreted (sketch -0.020, L = 1 -0.017). A single reference throughout, or a clear visual separation, is needed.

---

## 4. Minor issues

1. **Fig. 1.** The y-axis ("held-out recall") extends to above 1.5 to make room for the legend, and recall cannot exceed 1. Cap the axis at 1 and move the legend. Add interval bands, since the caption itself says the intervals reach beyond 0.05.
2. **The "robust page detector of ours"** (Table II, Section V, and part of the sky130 logic area) is neither described nor cited. Its inclusion in the post-layout area means the per-slot area is "not isolated". Remove it from the layout or isolate the slot area.
3. **"Registered" is used throughout** for rules committed to a private git repository. Use "pre-specified" unless an external registry is used.
4. **Ref. [32]** cites two versions of the nRF52840 specification ("v1.1 and 3.0"). Cite the one used and give the table or section for 156 pJ/cycle and 21.4 nJ/bit.
5. **Storage capacity.** A night (1.73 GB) exceeds the 1 Gbit part that is priced. The assumption of "a larger part with the same per-page cost" should be justified with a datasheet, since read latency and page size differ across densities.
6. **The 4 KB logical page** spans two 2 KB physical pages of the W25N01GV. State this, since it sets the 129-199 us read time and P.
7. **The "45 nm estimate"** row in Table I mixes a per-operation estimate with board cycle counts. Either drop it or label it as indicative only.
8. **Precision** is reported as 0.06 / 0.03 in Section V and as "0.05-0.07 ... 0.03" in Section IX. Use one.
9. **The recency-weighted sketch** (147 values, 144 products per written sample) is evaluated only in floating point and its test was inconclusive. Consider removing it from the main tables, or mark it clearly as exploratory everywhere it appears (Table II marks "s" in only some cells).
10. **"Exact in practice"** for the warm-up is too strong given Ts = 8192 does not converge within 32 pages. Use "converged on the design signals for Ts <= 2048".
11. **Section VII, "State loads only when a detection pass is armed ... so the other modes give identical results".** This statement needs a reference to a regression result, i.e., which tests show the P03 or other modes unchanged.
12. **The STA/LTA lane exceeded its own LUT prediction** (+857 vs <= 488 LUT). The explanation (two variable shifts per slot) suggests restricting time constants to a small set or using a shared barrel shifter. Comment on this.
13. **Data availability.** Releasing scripts, trial lists, seeds and RTL "with the final version" is late. Reviewers should have access now.
14. **Typography.** Intervals are written in a mix of "(a to b)", "[a, b]" and "a-b". Unify.

---

## 5. Decision probabilities

**If submitted now:**

| Decision | Probability |
|---|---|
| Reject (including reject and resubmit) | 50 % |
| Major revision | 40 % |
| Minor revision | 8 % |
| Accept | 2 % |

Rationale: the fit is borderline (no physical node, mostly modelled energy), the significance is unclear (M1), the hardware benefit is latency-only and depends on unimplemented features (M2), the evidence comes from one night of one data set (M3), and the manuscript is very dense. Candour and careful bookkeeping keep it from a desk reject.

**If the top three major issues (M1-M3) were resolved:**

| Decision | Probability |
|---|---|
| Reject | 15 % |
| Major revision | 40 % |
| Minor revision | 38 % |
| Accept | 7 % |

---

## 6. Single most valuable change

Demonstrate a concrete, measured node scenario in which the choice of start actually matters. Build or emulate the recorder with real serial NAND, measure a real MCU baseline, and define a specified host query mix (many short, re-configured interval queries, with caching and merging). Then show end-to-end energy and latency, including the radio and recording power, for stateful scan, warm-up, lookback and page-local detection. That one experiment would establish whether the problem is real for a sensor node (M1), turn the hardware claims from bounds into measurements (M2), and give Sensors J readers the system-level result the journal expects.
