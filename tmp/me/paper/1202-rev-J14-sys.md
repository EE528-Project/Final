# Review J14 (systems / hardware), IEEE Sensors Journal

Manuscript: "Adaptive Event Detection on Archived Flash Pages: Why Page-Level Normalization Fails, Three Exogenous Starts, and a Read-Path Datapath" (10 pages + 3-page supplement ledger)

Reviewer focus: sensor-node systems, embedded/low-power hardware, event detection.

## 1. Summary

The paper considers a recorder that archives raw samples (24 kHz audio, 10 h/night, 421,875 pages of 4 KB) in NAND and runs a recursive adaptive detector (running-mean baseline b and scale s, threshold k*C*s) on the flash read path, configured at query time (R1). It needs a page's answer to be the same in every query (R2) and costs every extra page read (R3). It argues that starting the recursion from the page's own statistics ("page-local", i.e. page-level normalization) lets the page's events inflate their own threshold, a read-path version of CFAR target masking. The main empirical result is a registered test on BirdVox-full-night (one night, six co-located units): at exactly 10x the true-event bytes, page-local recall is 0.200 against 0.391 for a page-scoped stateful reference (-0.191, -0.248 to -0.135; X98). The loss shrinks to -0.073 on NBM European recordings (X100). Three "exogenous" starts are compared: a 17-value write-time sketch of page j-1, a converged warm-up over W pages, and bounded lookback over L pages. A read-path datapath (FPGA, Artix-7, 5,528 LUT / 3,832 FF / 38 DSP / 1 RAMB36 at 50 MHz; sky130 post-layout estimate) supports these starts with a 4 KB replay buffer, a keep bit, staggered state slots and a recursive STA/LTA lane. It is bit-exact against a reference model in RTL and on a board with a flash emulator. Against a static cycle bound for an optimized Cortex-M4, it scans a night 5-11x faster (104 MHz QSPI) at similar modelled energy, but only if its clock were gated while it waits, which the layout does not implement.

The statistical discipline is unusual and commendable: registered rules, chance baseline, mask controls, a ledger that includes failed and inconclusive tests, and a candid limitations section. I checked the main numbers against the result files and they are reproduced correctly. My concerns are about significance, whether the hardware claims hold up at the system level, and the gap between what the paper recommends and what the hardware implements.

## 2. Fit, significance, closest prior work

Fit with IEEE Sensors Journal: borderline. The topic is storage-side signal processing for energy-constrained sensor nodes, which is in scope. But the paper has no sensor, no physical node, no real NAND, and no measured node power. Every energy figure is a datasheet model, the comparison MCU is a static bound, and the board reads a flash emulator. Most of the manuscript is a statistical evaluation of start states on public audio corpora. A Sensors J reader would expect a measured prototype or a deployment. The architecture/statistics mix may suit IEEE TCAS-I, IEEE IoT-J, ACM TOSN or an embedded-systems venue better, unless the node side becomes much more concrete.

Significance: limited, for two reasons.
(i) The negative result is predictable once it is stated. Normalizing over an 85 ms block (P = 2,048 samples) with a scale time constant Ts = 8,192 samples (341 ms, the value the reference picks in every BirdVox unit, X99) is exactly the regime where CFAR target masking is expected. The paper's own experiments show the "failure" is a block-length effect. The loss falls from -0.23 at 43 ms pages to -0.02 at 341 ms pages (X56). Aligned 4-page (341 ms) block normalization loses only -0.026 (X99b). None of the cited "common practice" examples normalizes at anything near 85 ms: PCEN per 75 s segment, per-spectrogram means, per-window or monthly seismic normalization. No cited storage system normalizes per flash page. Page-local normalization is therefore close to a straw man, apart from the authors' own earlier page-local design.
(ii) The remedies are elementary: start from the previous page, look back L pages, or warm up. The paper's own cost model says the warm-up is cheap: 649.3 uJ against 236.4 uJ for a one-page query, negligible in a whole-night scan. A bounded read count "matters only when reads are expensive or many short queries arrive", and the paper concedes that this query mix is "argued, not measured". So the paper solves a problem whose cost to a deployed node is not shown.

Closest prior work:
- In-storage / near-data filtering: Active Flash, Summarizer, INSIDER, Biscuit, YourSQL (all cited).
- Sensor-node flash storage and query pushdown: TSAR, Diao et al., Mathur et al., MicroHash, FlashDB (cited).
- CFAR masking and censoring: Rohling, Gandhi and Kassam (cited).
- Block-parallel recursive filtering: Nehab et al., Belletti et al. (cited).
- Missing, and directly relevant for this journal: low-cost energy-constrained acoustic recorders that store to SD cards and run on-device detectors, i.e. AudioMoth (Hill et al., Methods Ecol. Evol. 2018) and on-device detection on AudioMoth (Prince et al., Sensors 2019). Also missing: the PCEN analysis for bioacoustic detection by Lostanlen et al. (IEEE SPL 2019, "Per-channel energy normalization: why and how"). Real recorders write to SD/eMMC behind an FTL, not to raw serial NAND with page-level access. The architecture's premise (a datapath on the raw-page read path) needs to be argued against that baseline.

## 3. Major issues (most severe first)

### M1. The headline hardware advantage does not survive a system-level reading

The abstract and conclusion lead with "scans a night 5-11 times faster than a static bound for an optimized Cortex-M4". Each qualifier below shrinks this:

(a) 104 MHz QSPI. 5-11x needs a 104 MHz quad SPI. The MCU-side energy figure (156 pJ/cycle = 52 uA/MHz x 3 V) comes from the nRF52840 [36], whose QSPI peripheral runs at up to 32 MHz. At 32 MHz the paper's own figure is 3-5x. The implemented QSPI read port in the supplement (X88) needs 16,468 clocks per page. At the 50 MHz SoC clock used elsewhere that is about 329 us, inside the 32 MHz range of Table I (306-376 us) rather than the 104 MHz range (129-199 us). The realistic headline is therefore 3-5x.

(b) Pipelining that was not built. Scan time = pages x max(read, processing) assumes the next page's transfer overlaps the replay passes. The limitations admit that "our single-buffer board does not show" this. Unpipelined, a page costs read + processing = 251-342 us at 104 MHz, i.e. 1.8-2.4 min per night instead of 0.9-1.4 min. The speed-up against the M4 bound (6.7-10.3 min) falls to roughly 3-6x even at 104 MHz.

(c) End-to-end latency is set by the radio. Sending the detected events takes 2.6 min per night (Table I). The time to deliver a report is therefore about max or sum of {scan, 2.6 min}. Even with overlap, the datapath delivers in about 2.6 min against 6.7-10.3 min for the M4 bound, i.e. 2.6-4x. Without overlap it is about 3.5-4.0 min against 9.3-12.9 min, i.e. about 3x. The paper itself says that "after acceleration the radio rather than the read path sets the time", yet the abstract still quotes the scan-only ratio.

(d) The baseline is unmeasured. The comparator is a static cycle bound (61-94 k cycles/page), not a measurement. The compiled C the authors estimate needs 156-199 k cycles. The only measured firmware is on the authors' own RV32IM (465,643, or 303,132 optimized, cycles/page). A measured M4 implementation (e.g. CMSIS-DSP FIR plus the recursion) is a modest effort and is required. A faster DSP-capable MCU at 150-200 MHz would make the scan nearly flash-bound, which removes the latency argument. Low-power MCU families quoting several times lower uA/MHz than 52 uA/MHz would also change the energy row. At least one such comparator should be discussed.

(e) There is no energy gain from specialization. At 76.0 mW while busy and 122-143 us per page, the sky130 datapath spends about 9.2-10.9 uJ per page, i.e. about 5 nJ per sample. That is the same energy per sample as the Cortex-M4 bound executing roughly 30-46 cycles per sample at 156 pJ/cycle. A fixed-function accelerator with no energy advantage over a general-purpose MCU is a weak hardware contribution. 79% of the power is clock tree, flop clock pins and the SRAM macro. There is no clock gating, and parity with the M4 holds only under the unimplemented gating. Ungated, the datapath costs 9.7-24.6 uJ per page, worse than the M4 bound at slow reads. The two figures also come from different process nodes (130 nm open PDK estimate against a commercial MCU datasheet), which the text should say.

(f) The post-layout estimate is not the design described, and is not clean.
- The STA/LTA lane was added in X92 (12-02). The sky130 P&R and power runs (X89 and X90, 12-01) predate it, so the layout and the 76.0 mW figure exclude the 857-LUT / 183-FF lane that the text and Table IV describe as part of the design. The manuscript does not say which RTL version was laid out.
- The PDN check reports VDD-to-VSS shorts at the macro (521 PSM short warnings in hw/asic/reports/par/psm_shorts_count.txt). The text says only "not sign-off clean".
- The activity is one 25,876-clock (about 0.5 ms) synthetic test.

Revision: report end-to-end report latency (scan plus radio) at 32 MHz QSPI as the primary figure. Measure the M4 (and preferably one modern low-power MCU) on hardware. Either implement double buffering and clock gating, or drop the claims that depend on them. Lay out the design that is actually described, and state the PDN status quantitatively. Measure node-level power on a board with a real NAND part rather than an emulator.

### M2. The architecture is not derived from the paper's own recommendation, and the recommended default is not implemented

The design guide makes the 17-value stored sketch "the default", with lookback where it measurably helps and warm-up when reads are cheap. Neither the sketch start nor the warm-up needs the two statistics passes, the 4 KB replay buffer or the reversed replay. Both need only a register load and one streaming detection pass, so the hardware could be single-pass at about 1 cycle per sample, roughly a third of the present 6,079-7,146 cycles per page. The buffer macro is about half the placed area (0.722 mm^2 next to 0.772 mm^2 of logic) and 23.6% of power (18.0 of 76.0 mW). The datapath is built around page-statistics starts, which the paper argues against; only lookback-from-page-statistics and the backward pass need the buffer.

Conversely, the default start needs a write-path computation (mean plus 16 autocovariance lags per page) that the hardware does not have. Its cost was never modelled: the paper bounds it only by the 147-value recency sketch, at 4.05 uJ per written page for a hypothetical ASIC write path or 332.3 uJ in firmware. The firmware bound is useless at this workload: 332.3 uJ x 421,875 pages = 140 J per night, about 1.9x the 74 J daily budget. "A read-path datapath supports all three starts" is true only in the sense that a start can be loaded into registers.

Revision: model the 17-value sketch's write cost directly (firmware cycles per sample on the M4, and an ASIC estimate). Add a single-pass variant of the datapath for sketch and warm-up starts, with its area, power and cycles. Re-derive the hardware recommendation from the accuracy/cost guide.

### M3. Evidence base and operating point: narrow, near chance, and the objective is not the metric

(a) Replication. The registered loss rests on one night of six co-located units of one site. The six "units" are the replicates for every interval, so site-level and night-level variation is not sampled. The paper says this, but the abstract does not.
- The independent replication (NBM, X100) is a third of the size (-0.073). It uses six random file folds (not recordists or sites, so the same recordist can appear in several folds) and labels that may be incomplete.
- Every other independent test was not evaluable, inconclusive, or not judged (X57, X67, X72, X75, X76). The pooled -0.054 over 20 units is post hoc.

(b) Operating regime. The detector works close to chance.
- Precision is 0.03-0.06. At X55's selected setting, page-local recall is at or below the chance 95% quantile in 4 of 6 units (X91; e.g. unit 01: 0.147 against chance 0.105, quantile 0.206; units 02 and 10 equal their quantiles).
- Matching uses +-1,200 samples (+-50 ms) for calls that fill about 0.06 of an 85 ms page, i.e. about 5 ms.
- A recall difference of about 0.2 between two detectors that are both near chance tells a user little about a usable detector. The operating point (10x bytes) was fixed after the first registered test (2x) was inconclusive, on the same recordings.

(c) Metric against objective. R6, decision equality with the stateful detector, is the stated accuracy objective, but no test reports decision agreement on flight calls. Only recall at matched bytes is reported.
- Lookback L = 2 recalls more than the reference (0.417 vs 0.391 in X98, higher in 4 of 6 units and equal in 1; +0.028 in X99, +0.016 on the datapath grid in X99b). So the reference is not an upper bound, and "within 0.05 of the reference" does not measure R6.
- The design-guide claim that "lookback is better than the sketch" (+0.045, X98) is driven entirely by this over-performance of L = 2. L = 1 (0.374), previous-page statistics (0.376) and the sketch (0.372) are indistinguishable, and the difference vanishes on NBM (sketch -0.009, L = 2 +0.005).

Revision:
- Report page-level decision agreement with a converged stateful detector (the R6 metric) next to recall.
- Explain why L = 2 exceeds the reference. Masking of page j by events in page j-1 under the stateful scale, which the paper mentions in passing under Proposition 3, is a candidate.
- Show the start-state effect with a front end that works well on flight calls (e.g. multi-band PCEN, the field's standard) at an operating point with useful precision.
- Split NBM folds by recordist/site.
- Move "one night, six co-located recorders" and the NBM effect size into the abstract's first sentences about evidence (partly done).

### M4. Overclaims about the converged warm-up, and mislabelled reference rows

The abstract and conclusion say "a converged warm-up is exact and cheap per query". The evidence is X32, which has these limits:
- It uses design signals only (ECG and injected pulses), one knob (2.25), and a "whole log" that is the first min(64, pages) pages.
- For Ts = 8,192 it reaches 100% agreement "not within 32 pages". Ts = 8,192 is the value the BirdVox reference selects in every unit (X99), and 10 of 48 detector-by-unit selections in X99b (page-local and lookback variants) use Ts = 32,768.

The limitations admit that exactness was "observed on the design signals, not on flight calls", but the abstract, contributions and conclusion state it without qualification. Table II labels the reference rows "converged warm-up" although X55, X62 and X98 used 16 warm-up pages, which by the paper's own Observation 1 is not converged at Ts = 8,192 (the limitations say so). The 649.3 uJ one-page warm-up cost implies about 33 reads (649.3 - 236.4 = 412.9 uJ at 12.5 uJ per read). That would be several times higher at Ts = 32,768, the datapath's largest time constant.

Revision: measure warm-up convergence on flight calls at the selected configurations. Give W as a function of Ts with its energy. Rename the 16-page reference "stateful, 16-page warm-up". Qualify "exact" everywhere.

### M5. The motivating service scenario contradicts the energy budget

R1 is motivated by re-configured queries ("a threshold sweep, another species' filter, other time constants") that each rescan the night. The paper's own energy model allows about one full rescan a day for every design (1.0-1.4 at 20% of the budget). So the multi-query scenario that motivates query-time configuration and the speed requirement cannot happen on the node. A threshold sweep in particular does not need a rescan: one scan at a low k that returns each candidate event's peak margin (y-b)/(C s) lets the host sweep k offline. Session lengths (1/5/15/30 min) are assumptions ("we have no measured session lengths"), and the 20% query share is arbitrary.

Revision: give one concrete query workload grounded in a real deployment (who queries, how often, with what reconfiguration), and show which design choice it binds. Discuss host-side threshold sweeps from margin output. Alternatively, present speed as secondary and energy-neutral.

### M6. Presentation: the manuscript reads as a test ledger, and the theory does not address the observed regime

The text is a dense sequence of test codes (X55, X62, X66, X81, X82, X91, X93, X97, X98, X99, X100), intervals and caveats. Many sentences carry three or more parenthetical CIs. Table II mixes four metrics against two different references, with smoke-test superscripts, and is very hard to read. Section IV's Proposition 3 ("can miss arbitrarily strong events") needs an event to fill at least about 51% of a page at Ts = 8,192, while a flight call fills about 0.06. The paper concedes that the observed losses "lie in a finite-strength regime that Proposition 3 does not size".

The explanation that does fit the data is buried in Section V. The page-local start raises the threshold at the calls by a median of 10% (IQR 4-21%), and the missed calls peak at 1.06-1.37x the threshold. That simple, quantitative account should lead, and Proposition 3 can move to an appendix. Fig. 2 is a box diagram. A hardware contribution in this journal needs a microarchitecture figure (pipeline stages, word widths, slot update unit, buffer addressing, where the keep and reverse bits act). The registration lives in a private repository and data and code are promised only "with the final version". Reviewers cannot verify either.

Revision:
- Cut the main text to one primary finding per section, with test codes in the supplement.
- Split Table II into an accuracy table (one reference) and a cost table.
- Add a datapath block diagram.
- Make scripts, trial lists and RTL available to reviewers now (an anonymized archive is fine).

## 4. Minor issues

1. Abstract: "recalled 0.191 fewer calls" should be "recall lower by 0.191". It is a difference in recall, not a count of calls.
2. Table I: the "RV32IM firmware (meas.)" row has measured cycles but modelled energy (465,643 cycles x 156 pJ, the nRF52840 per-cycle figure applied to a different core). Label it so.
3. Table I note: a night is 13.8 Gbit against the 1 Gbit W25N01GV priced. Assuming "a larger part with the same per-page cost" is untested. Serial NAND of this size is uncommon, and recorders use SD/eMMC with an FTL. Discuss what changes behind an FTL.
4. Table III and Section VI: the extra energy for L = 2 is given as 25.1 uJ, yet the one-page query costs 248.9 uJ against 236.4 uJ page-local, a 12.5 uJ difference. Per page of a 64-page scan, page-local (122.0 uJ) is dearer than lookback (105.2 uJ). Presumably page-local sends more bytes, but this must be stated or readers will see an arithmetic error.
5. W ranges disagree. The introduction and the Table II note say "2 to more than 32"; Observation 1 and Table III say "4, 16, more than 32". The 2 comes from Tb = 512 at Ts = 512 in X32. Harmonize.
6. Fig. 1: the y-axis runs to 1.5 for recalls of at most about 0.6. The stateful, sketch and lookback curves overlap and cannot be told apart. No intervals are shown. The figure is exploratory but sits next to the registered result. Rescale, add intervals or use a difference-to-reference panel, and mark the registered operating point.
7. Section VII: "47 % of the placed area" holds against the 1.542 mm^2 design area, not against logic plus macro (0.722 / 1.494 = 48%). Name the denominator.
8. Board verification coverage. In X96, 12,477 of 13,216 STA/LTA events come from ECG, and seismic and vibration trials produce 0 events. Event-level bit-exactness therefore exercises few non-ECG event paths, and BirdVox pages were not run on the board. Compare state traces, not only events, and run some flight-call pages on the board.
9. The accelerator (5,528 LUT, 38 DSP) is larger than the RV32IM core it serves (4,148 LUT, 4 DSP, same report). Say so when discussing cost.
10. NBM (X100): state the native sample rate and any resampling, the recorder types, and whether the recorders are battery-powered nodes. The label band (2.5-8.5 kHz) differs from the front end (2-9 kHz). Note that random file folds can place one recordist in several folds.
11. Detector definition: give P in time units at first use (85 ms at 24 kHz). The 43 ms and 341 ms figures in Section V are otherwise hard to relate.
12. There is no multiplicity correction across about 40 ledger entries. The supplement names one primary claim per data set; repeat that in the main text, near the first p-value.
13. "Sign-flip p = 0.031, the smallest possible with six units": state two-sided.
14. The title has three parts and is long. Something like "Starting Adaptive Detectors on Archived Flash Pages: Accuracy, Cost and a Read-Path Datapath" would serve better.
15. Section III, "Energy is not the gain": the comparison should name its unit (J per night scan) and process node before the conclusion.
16. Reference [36] cites two versions (v1.1 and 3.0) of the nRF52840 specification. Cite the version the numbers come from.

## 5. Decision probabilities

Now: reject 45 / major revision 46 / minor revision 8 / accept 1.

If the top three major issues (M1 system-level hardware claims; M2 architecture against recommendation and the unimplemented sketch write path; M3 evidence/operating point/R6 metric) were resolved: reject 18 / major 47 / minor 31 / accept 4.

## 6. Single most valuable change

Re-ground the hardware claim at the system level on a real node. Build or measure the node with a real NAND part, a 32 MHz QSPI (the reference MCU's limit), a measured Cortex-M4 implementation and measured node current. Report end-to-end report latency (scan plus radio) and energy per night. Then size the datapath for the start the paper actually recommends: a single-pass sketch or warm-up datapath, without the replay buffer, with clock gating, and with the sketch's write cost quantified. If a 2.6-4x end-to-end latency gain at equal energy is still the result, the paper should say so plainly and argue why that matters to a deployment. If it is not, the paper's contribution is the start-state analysis, and it should be repositioned toward a venue for that.
