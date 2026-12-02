# Review J15 (systems / hardware), IEEE Sensors Journal

Manuscript: "Adaptive Event Detection on Archived Flash Pages: Why Page-Level Normalization Fails, Three Exogenous Starts, and a Read-Path Datapath" (10 pp. + supplement ledger).
Reviewer profile: sensor systems, low-power nodes, embedded sensing hardware, event detection.
Numbers below were checked against results/ (X56, X64, X64b, X80, X88, X95, X98, X99b, X100, X100b, board_v3/X96) and hw/asic/reports/par, hw/vivado/reports_v4.

## 1. Summary

The paper considers a recorder that stores raw samples in NAND flash and runs a recursive adaptive amplitude detector (running-mean baseline b and mean-absolute-deviation scale s, threshold k*C*s) on the flash read path. The detector is configured at query time (R1), should give a page the same answer in every query (R2), and should read few extra pages (R3). Because the recursion has no natural start on a page, the authors compare start states:
- page-local (page j's own mean and MAD; "endogenous"),
- a stored 17-value write-time sketch of page j-1,
- a converged warm-up over W earlier pages,
- bounded lookback over L earlier pages.

Main empirical claim: on BirdVox flight calls (one night, six co-located units), page-local detection loses recall against a page-scoped stateful reference: -0.191 (-0.248 to -0.135) at matched bytes (X98, registered, fresh segments); -0.129 against a 96-page-warm-up reference (X99b). On NBM community recordings the loss is -0.073. Exogenous starts recover most of it. At a fixed Ts >= 2,048, two pages of lookback beat the sketch by 0.017-0.042 (X100b).

Theory: a window observation, a contraction bound for lookback, and a proposition that a page-statistics start can miss arbitrarily strong events that fill at least about half a page.

Hardware: a datapath beside an RV32IM SoC with three passes per page (two statistics passes, one detection pass), a 4 KB replay buffer, a reversed replay, three staggered state slots, a keep bit and a recursive STA/LTA lane.
- FPGA: Artix-7, 5,528 LUT / 3,832 FF / 38 DSP, 50 MHz with 1.254 ns slack. Bit-exact on an Arty board with a flash emulator.
- sky130 post-layout estimate: 0.772 mm^2 logic plus a 0.722 mm^2 SRAM macro, 76.0 mW busy.
- Against a static cycle bound for a Cortex-M4, the datapath scans a 421,875-page night 5-11x faster at 104 MHz QSPI (3-5x at 32 MHz). Energy is similar only with clock gating that is not implemented.

## 2. Fit, significance, closest prior work

Fit. Moderate. The setting (storage-centric sensor nodes, in-node query processing, low-power detection) is within the journal's scope. However, the sensing content is thin:
- No sensor or node is built or measured.
- The node is a datasheet model; the recordings come from units whose power supply is "not specified".
- The hardware is an FPGA soft-SoC reading a flash emulator.
- The daily energy budget leaves out sensing entirely (see M1).

For IEEE Sensors Journal, a system contribution of this kind would normally be grounded in a measured node, or at least a complete node energy budget.

Significance. The observation is useful but narrow: restarting a slow normalizer on short blocks lets in-block events inflate their own threshold. That is target masking in CA-CFAR detectors [8], and the STA/LTA trigger-freezing practice [26], moved to a read path.

The paper's own data show the effect is governed by the normalization block length relative to the event and to Ts:
- The page-local loss shrinks from -0.23 at 43 ms pages to -0.02 at 341 ms (X56).
- Aligned 4-page block normalization is within -0.026 (-0.060 to +0.008) of the converged reference (X99b).

So "page-level normalization fails" is true for 85 ms pages with Ts >= 2,048, not in general. The paper says this itself for fast normalizers ("benign when the normalizer is fast relative to the block"). The detector is a single-band amplitude detector with precision 0.03-0.07 on flight calls, far from what the bioacoustics community deploys. That limits the practical weight of a 0.07-0.19 recall difference.

Closest prior work:
- Storage-centric sensor networks and push-down queries: TSAR [5], Diao et al. [6], Mathur et al. [14], MicroHash/FlashDB [9]-[11], EmbedDB [13].
- Near-data/in-storage filtering: Active Flash [15], Summarizer [16], INSIDER [17], Biscuit [18].
- Exact block-parallel linear recursions with carries [22], and overlapped blocks with a decaying padding horizon [23]. Bounded lookback is essentially [23] applied to a nonlinear recursion.
- CFAR masking and censored/OS estimators [8], [24], [25].
- Replicated per-window state in FPGA stream processors (Glacier [30]) and tail-canceling IIR filters [31], which the authors correctly place at the two ends of their slot family.

The novelty is the combination (query-time configuration plus page-granular reads plus the R2 requirement) rather than any single mechanism. The paper states this fairly in Section II.

## 3. Major issues (most severe first)

### M1. The node energy model omits sensing, so the paper's central systems conclusion is an artifact of the chosen budget

Table I and Section III set the daily budget at 74 J (27 kJ over a year). host/exp2/x64_params.json: 27,000 J battery, sleep 39.5 uW, "sensing excluded".

The node records 24 kHz audio for 10 h every night. A frugal acquisition chain draws a few mW: an analog or PDM MEMS microphone, an ADC or PDM interface with DMA, and an MCU that wakes per buffer. 2-3 mW over 36,000 s is about 70-110 J (reviewer's order-of-magnitude estimate). That alone matches or exceeds the whole 74 J budget, before the 20.3 J the paper itself charges for writing the night's pages (27 % of the budget; 79 J at the maximum write energy). As specified, the node cannot record a night on the stated budget.

This matters because the paper's most quoted systems conclusions are derived from the budget:
- "energy limits every design to about one full rescan a day, so the gain is latency within a host session, not energy or throughput" (abstract, Sections I and III, conclusion; X95);
- the 20 % "set aside for queries" share;
- the lifetimes implied by Table III.

If the battery is sized to actually record (several times larger), a 10-15 J scan becomes a few percent of the daily spend. The "about one rescan a day" ceiling disappears, and throughput (rescans per day) becomes a legitimate benefit again. If instead the budget is truly 74 J, the node must record far less, and the workload of Table I is not the workload.

Revision:
- Give a complete daily energy budget: acquisition front end, MCU duty cycle, flash writes, sleep, queries. Use measured or datasheet values for a named microphone and ADC path.
- Size the battery from that budget and re-derive every rescan count and share in Table I, Section III and X95.
- Alternatively, drop the rescans-per-day analysis and state energy per scan only.
- Either way, remove "energy limits every design to about one rescan a day" unless it survives a budget that includes sensing.

### M2. The hardware speed and energy claims rest on unimplemented features, an unmeasured baseline and a flash interface that does not exist

The abstract and conclusion lead with "scans a night 5-11 times faster ... with a 104 MHz quad SPI (3-5 times at 32 MHz)". Each of the following weakens it.

(a) Flash interface.
- The 104 MHz rows assume a QSPI port and NAND part that are not built.
- The only flash read port in the design (X88, supplement) is a NOR-style 0x6B quad-output-read port with SCK = clk/2, simulated against a behavioural NOR model written by the same author. At 50 MHz it needs 16,468 clocks per 4 KB page, i.e. 329 us. That is slower than the paper's 32 MHz row (306-376 us), and it has no NAND page-read-to-cache step or tRD.
- The board reads an SRAM-programmed flash emulator.
- The paper's MCU energy figure (156 pJ/cycle) and BLE figures come from the nRF52840 [36], whose QSPI peripheral runs at up to 32 MHz.
- The realistic headline is therefore the 32 MHz figure: 2.6-4.7x by the paper's own numbers (6.7/2.6 and 10.3/2.2). The paper rounds this to "3-5x".

(b) Pipelining is not built.
- Scan time = pages x max(read, processing) assumes the next page's transfer overlaps the three replay passes. The limitations state that "our single-buffer board does not show" this.
- Unpipelined, a page costs read + processing: 251-342 us at 104 MHz, i.e. 1.8-2.4 min per night instead of 0.9-1.4 min.
- The speed-up over the Cortex-M4 bound then falls to roughly 3-6x at 104 MHz, and lower at 32 MHz.

(c) Clock gating is not implemented. Energy parity with the M4 bound holds only with gating.
- 79 % of the 76.0 mW is clock tree, flop clock pins and the SRAM macro.
- Ungated, the datapath costs 9.7-24.6 uJ per page, worse than the M4 bound (9.5-14.7 uJ) at slow reads.
- The 45 nm row (1.2 uJ/page, of which 0.94 uJ is the waiting core) is a per-operation Horowitz estimate that ignores clock, SRAM and control. It differs from the post-layout figure by about 35x in the datapath's own share and carries no information. It should be dropped.

(d) The baseline is not measured.
- The comparator is a static instruction-timing bound (61-94 k cycles/page). The authors' own estimate for compiled C is 156-199 k cycles.
- The only measured firmware is on the authors' RV32IM, and that row's energy is not measured either: 465,643 cycles x 156 pJ = 72.6 uJ, the nRF52840 per-cycle figure applied to a different core, yet Table I labels it "(meas.)".
- Table I also uses the unoptimized 465,643 cycles while Section III quotes the optimized 303,132.

(e) End-to-end report latency is set by the radio. Sending the detected events takes 2.6 min per night (Table I), longer than the accelerated scan. The paper says so in Section III, but the abstract still quotes scan-only ratios.

Revision:
- Implement double buffering and clock gating, or remove every claim that depends on them from the abstract and conclusion.
- Make 32 MHz QSPI the primary figure.
- Measure a Cortex-M4 implementation on hardware: CMSIS-DSP FIR plus the recursion, on the nRF52840 the paper already prices.
- Report end-to-end report latency (scan plus radio) as the headline.
- Read a real NAND part on the board, or state plainly that the flash path is modelled.

### M3. The design space omits the start the paper's own data favour: longer (block) normalization

The framing (title, abstract, contributions) is that page-level normalization fails and that exogeneity is what matters. Two results in the paper contradict that framing:
- X56 (registered): the page-local loss falls from -0.23 at 1,024-sample (43 ms) pages to -0.02 at 8,192-sample (341 ms) pages.
- X99b: aligned 4-page block normalization lies -0.026 (-0.060 to +0.008) from the converged reference. Its difference to L = 2 lookback is inconclusive (-0.042, -0.086 to +0.002). With a transferred threshold it is -0.073 (-0.170 to +0.024). The 2-page block is -0.076 (-0.121 to -0.032).

Aligned block normalization is endogenous: it contains page j's events, diluted 4x. Yet it recovers nearly the whole loss.
- The relevant variable is therefore the share of the start statistics that page j's own events contribute (block length relative to event extent and to Ts), not the endogenous/exogenous dichotomy. X81 already found that exogeneity is "necessary but not sufficient". X99b suggests it is not necessary either.
- An aligned block start also meets R2 by construction. It costs at most 3 extra reads for a one-page query (1.5 on average) and none for block-aligned contiguous queries. It needs no write-time state, so it competes directly with the sketch and with lookback.

Yet block normalization appears in neither Table III, the design guide (Section VI) nor the datapath.

Revision:
- Recast the main finding as a function of normalization length. Plot loss against block length / Ts on BirdVox and NBM; X56 is half of this already.
- Add aligned block normalization as a fourth start in Table III and in the design guide, with its read cost and R2 status.
- Discuss whether the datapath should implement it. It needs no slots: statistics over q' aligned pages, then one detection pass per page.
- Retitle accordingly. "Why page-level normalization fails" overstates what is shown.

### M4. Evidence and metric: a near-chance detector, one site, and a recall-at-matched-bytes metric that rewards start-induced threshold bias

(a) Operating regime.
- Precision is 0.03-0.07 for every detector, and recall is 0.2-0.4 at ten times the true-event bytes.
- Page-local detection is "barely" above chance (X91: 0.08 above random events with the same counts).
- The operating point (10x bytes) was fixed after the first registered test (2x) was inconclusive, on the same recordings, as the paper says.
- A recall difference between detectors that are this weak is a weak guide to deployed detectors (multi-band PCEN, small CNNs), which the paper itself cites as using block normalization successfully [1], [2].

(b) Replication.
- The registered loss rests on one night of six co-located units.
- The NBM replication uses six random file folds, not recordist- or site-disjoint folds, and possibly incomplete labels. Its effect is a third of the size.
- Every other independent test was not evaluable, inconclusive or not judged (X57, X67, X72, X75, X76). The 20-unit pool (-0.054) is post hoc.

(c) The metric is not the objective, and the text's explanation of a key anomaly is contradicted by the results.
- R6 (decision equality with the stateful detector) is the stated objective, but no flight-call result reports decision agreement. Only recall at matched bytes is reported.
- Lookback L = 2 exceeds the reference: 0.417 vs 0.391, +0.026 in X98; +0.016 in X99b under held-out selection.
- Section VI attributes the excess to "choosing a different structure". But results/X100b_fixed_structure.md (BirdVox fresh, X98 data, fixed Tb = 32, Ts = 8,192) gives L = 2 at exactly +0.026 with the structure fixed. The contraction factor there is c = (1-1/Ts)^(LP) = 0.61, so 61 % of page j-2's start error remains.
- A lookback that has not converged and still beats its own limit means the start error itself helps at matched bytes. A plausible mechanism: an inflated initial scale suppresses false alarms and frees budget for true events. The same metric is used to score page-local detection.
- The design-guide claim "at Ts >= 2,048 two pages of lookback recalled more than the sketch" (0.017-0.042) is of the same size as this unexplained excess.

Revision:
- Report page-level decision agreement with a converged stateful detector next to recall.
- Report precision or false alarms per hour at each operating point.
- Explain or remove the "different structure" sentence, and analyse why L = 2 exceeds the reference at a fixed structure.
- Use recordist/site-disjoint folds on NBM.
- Show the start-state effect with at least one front end that works on flight calls at useful precision.

### M5. The architecture is built around the starts the paper argues against

The three-pass, buffered datapath is 6,079-7,146 cycles per page, about 3-3.5 cycles per sample. It exists to compute page j's own statistics (passes 1-2), to replay them (4 KB buffer), and to run a backward pass (reversed replay). Those serve the page-local and backward-pass starts, both shown to fail on the target data ("the backward-pass start loses as much as page-local detection on flight calls"). The slots also start each page from that page's own statistics, which forces the two statistics passes before the detection pass.

The SRAM macro is about half the placed area (0.722 of 1.542 mm^2) and 18.0 of 76.0 mW (hw/asic/reports/par/power_vcd.txt).

A slot started at page i from page i-1's statistics would avoid all of this. Those statistics are available from the previous detection pass, and the start remains exogenous, with one extra page of decay. Such slots, or a sketch-loaded start, or a warm-up start, need a single streaming pass at about 1 cycle per sample and no replay buffer. Cycles would drop by roughly 3x, and the "datapath at most 1.11x a 104 MHz read" margin would become comfortable. The 17-value sketch's write path (mean plus 16 autocovariance lags per page) is neither implemented nor costed; it is only bounded by the 147-value sketch (4.05 uJ ASIC, 332.3 uJ firmware per written page).

Revision:
- Evaluate a single-pass variant (previous-page-statistics slots, sketch or warm-up start, no buffer): area, power, cycles.
- Keep the buffered three-pass design only if a start that needs it earns its cost on the target data.
- Cost the 17-value sketch's write path directly.

### M6. Presentation and verifiability

- The text is a dense ledger: about 15 test codes, sentences with two or three parenthetical CIs, four metrics and two references in one table (Table II) with smoke-test superscripts. A Sensors Journal reader cannot extract the main result and the design rule without the supplement. One primary result per section, with codes moved to the supplement, would help.
- Proposition 3 needs rho >= 0.51 of a page at Ts = 8,192, against about 0.06 for a flight call. The paper concedes that the observed losses "lie in a finite-strength regime that Proposition 3 does not size". The quantitative account that fits the data sits in Section V: the threshold at the calls is raised by a median of 10 % (IQR 4-21 %), and missed calls peak at 1.06-1.37x the threshold. That account should lead; Proposition 3 can go to the supplement.
- Fig. 2 is a box diagram. A hardware paper needs a microarchitecture figure: pipeline stages, Q.16 word widths, the slot update unit, buffer addressing, and where the keep and reverse bits act.
- The registration is in a private repository, and code, trial lists and RTL are promised "with the final version". Reviewers cannot check either. An anonymized archive should be provided at review time.

## 4. Minor issues

1. Section III: "Even this bound is 2.6-11 times the time of a quad-SPI page read". The minimum is 0.953 ms / 0.376 ms = 2.53, i.e. 2.5. The same figure recurs in Section VII.
2. Section V cites "X99" for -0.129, the transferred -0.185, and the inconclusive block-vs-L = 2 comparison. These are X99b numbers (Ts <= 32,768 grid). The registered X99 gave -0.132 (-0.181 to -0.084), and its T3 verdict was "lookback better" (supplement). Label the source, and say that the grid restriction changed the T3 verdict.
3. "Lookback approaches the reference monotonically: -0.032, +0.001, +0.002, +0.003". The last three values lie within +-0.03 CIs and drift away from zero. Under held-out selection the X99b sweep is -0.032, +0.016, -0.007, +0.003, which is not monotone. Say "within noise of the reference for L >= 2".
4. Table III and Section VI give the L = 2 extra energy as 25.1 uJ, yet the one-page query costs 248.9 uJ against 236.4 uJ page-local, a 12.5 uJ difference. Per page of a 64-page scan, page-local (122.0) costs more than L = 2 (105.2). Presumably the radio bytes differ, but readers will see an arithmetic error. State the decomposition.
5. Table III's node model (X64) uses the 45 nm datapath estimate (1.19 uJ/page), a flash read of 11.35 uJ and a raw page of 812.6 uJ. Table I uses the sky130 figure, 9.7-16.4 uJ and 701 uJ. X80 gives a one-page query at 27 uJ, Table III at 236.4 uJ. Use one model, or name both and say why they differ (connection overhead, design-signal byte budgets).
6. Storage overheads are not stated. The 147-value sketch at 16 bits is 294 B per 4 KB page, i.e. 7.2 % more storage (X64b), and it serves only the nine (Tb, Ts) pairs fixed at write time, which is a partial violation of R1. Give the 17-value sketch's storage too (about 0.8 % at 16 bits).
7. Table I and Section I: the W25N01GV physical page is 2 KB. The 129-199 us range implies two array reads per 4 KB logical page. Say so at first use. The night (13.8 Gbit) needs 14x the priced 1 Gbit part. Recorders of this class normally use SD/eMMC behind an FTL, where a read-path datapath cannot sit unless the controller is custom. Discuss.
8. Fig. 1: the y-axis runs to 1.5 for recalls of at most about 0.65, and the legend covers the data area. The stateful, lookback and sketch curves cannot be told apart, and no intervals are shown. The sketch plotted is the recency-weighted one, not the 17-value sketch the text recommends. The figure is exploratory but sits beside the registered result. Use a difference-to-reference panel with intervals, and mark the registered operating point.
9. Section VII: "47 % of the placed area" is relative to the 1.542 mm^2 design area (which includes tap cells), not to logic plus macro (0.722/1.494 = 48 %). Name the denominator.
10. Board energy: "1-3 % more energy per requested page (3.18 against 3.15 uJ)" is 1 %. Say where 3 % comes from. Give the measurement method (XADC rails, baseline definition) and its resolution, since the difference is 0.03 uJ.
11. Board verification coverage. In X96, 12,617 of 12,836 STA/LTA events at L = 0 come from the two ECG sets. Seismic and vibration trials produce 0 events, and BirdVox pages were not run on the board. Event-level bit-exactness therefore exercises few non-ECG decision paths. Compare state traces, and run some flight-call pages on the board.
12. Timing margins: v4 meets 50 MHz with WNS 1.254 ns but WHS 0.028 ns (reports_v4/timing_summary.rpt). The sky130 run reports min slack 0.23 ns. Fine, but state the corners.
13. The accelerator (5,528 LUT, 38 DSP) is larger than the RV32IM core it serves. Say so when discussing cost, and compare with an FPU/DSP-equipped MCU core.
14. Observation 1 ("no function of a bounded window equals an infinite-impulse-response answer for every input") is immediate and need not be a numbered result.
15. "Hosts merge, cache and re-issue queries" motivates R2, but no example shows a host-visible failure when R2 is violated (for example a cached page whose events change on re-query). One concrete scenario would justify the requirement.
16. A threshold sweep does not need a rescan. One scan at a low k that returns each candidate's peak margin (y-b)/(Cs) lets the host sweep k offline. This weakens the "every re-configured query rescans the night" premise for the commonest reconfiguration.
17. No multiplicity correction across about 40 ledger entries. Repeat the supplement's "one primary claim per data set" in the main text near the first p-value. State that the sign-flip p-values are two-sided.
18. Reference [36] cites two versions (v1.1 and 3.0). Cite the one the numbers come from.
19. The title has three clauses and the abstract carries five intervals. Shorten both.
20. X32 defines "whole-log decisions" as the answer over the first min(64, pages) pages, with one knob (2.25), on design signals. "Exact in practice" (Section IV) should say this.

## 5. Decision probabilities

Now: reject 50 / major revision 42 / minor revision 7 / accept 1.

If the top three major issues were resolved: reject 20 / major 50 / minor 27 / accept 3. The top three are M1 (complete energy budget and re-derived service conclusions), M2 (measured baseline, 32 MHz/real flash, gating and double buffering implemented or claims withdrawn) and M3 (block normalization in the design space, finding recast by normalization length). The residual risk is M4: a near-chance detector and one site would still invite a "major" from a bioacoustics-aware reviewer.

## 6. Single most valuable change

Replace the modelled node with a complete, measured one:
- a daily energy budget that includes the acquisition front end;
- a real NAND part read over the QSPI rate the priced MCU supports (32 MHz);
- a Cortex-M4 implementation measured on the nRF52840 the paper already uses for its energy figures;
- end-to-end report latency (scan plus radio) as the headline.

The paper's systems conclusions all hinge on numbers that are currently modelled, bounded or unimplemented: the speed-up, energy parity, "about one rescan a day" and "latency, not energy". If a 2.6-4.7x latency gain at equal energy survives this, the hardware contribution is defensible for this journal. If it does not, the contribution is the start-state analysis and should be framed around normalization length (M3).
