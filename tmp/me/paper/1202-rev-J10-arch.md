# Review J10 (architecture reviewer), TCAS-I

Manuscript: "A Flash Read-Path Event Detector with State Lookback for Archival Sensor Nodes" (main_tcas.pdf, 12 pp., header "DRAFT, 2026-12-01"), with supplement (3-page ledger). Checked against results/X80, X83, X87, X89, X90, X92, X94, X95, hw/vivado/reports_v4/, and hw/asic/reports/{par,fold}/.

## 1. Summary

The paper targets an archival sensor node that stores raw 24 kHz audio in NAND flash. A host configures an adaptive running-mean detector at query time, and the detector runs on the flash read path. The authors argue that answers which do not depend on the query's shape must come from a bounded window of pages. A recursive detector's start state then sets its accuracy, and a start taken from earlier pages ("exogenous", via L pages of lookback) is preferable to one computed from the page's own statistics ("endogenous", page-local normalization). The proposed hardware is a small AHB accelerator: a 4 KB page buffer that is replayed for two statistics passes and one detection pass, a reversed-replay mode, three "staggered" state slots that give L <= 2 lookback at L extra reads per contiguous query, a programmable stagger, a folded variant, a keep bit, and a recursive STA/LTA lane. All of it is in Q.16 and bit-exact against a reference model in RTL simulation and on an Artix-7 board with a flash emulator. Sky130 place-and-route gives 0.772 mm^2 of logic beside a 0.722 mm^2 SRAM macro at 50 MHz and 76 mW. Accuracy evidence comes from injected targets in seven signals and BirdVox flight calls (two registered tests, one night, six units). There are also several mostly inconclusive or unjudged tests on independent recorders.

## 2. Novelty and significance for TCAS-I; positioning

**What is new.** Two things: stating the query-shape-independence requirement (R2) for read-path processing, and framing the start state as exogenous vs. endogenous. Both are useful observations at system and algorithm level. The authors themselves say the analysis is built from standard parts: a window argument, a contraction lemma, and CFAR-like self-masking (Sec. IX, Limitations). Proposition 3's regime (arbitrarily strong events covering a large page share) is not where the observed losses occur (Sec. VI, Checks, and VIII-D: "a single call fills about 0.06 of a page, far below rho*"). So the theory does not explain the measured effect.

**Circuit/architecture contribution.** Judged against TCAS-I's expectations it is thin. Every mechanism is conventional:
- the page buffer for multi-pass replay is a single RAMB36 / SRAM macro;
- the reversed replay is a down-counting address plus a half-word swap;
- the keep bit suppresses a state load;
- folding is plain time multiplexing of one update unit;
- the "staggered slots" are L+1 replicated state registers, scheduled by page index.

The authors place the slots themselves between Glacier's replicated per-window state [20] and tail-canceling IIR auxiliary state [21]. A family whose two ends are known designs, with the parameter in between, is an incremental contribution unless it comes with a nontrivial cost or performance result, and it does not. Each slot costs about 135 FFs and roughly 430 to 640 LUTs on the FPGA. The silicon cost of a slot is never isolated.

**Missing closest prior work (TCAS-I audience):**
- Block, look-ahead and incremental-state processing of recursive filters from the VLSI DSP literature (e.g., Parhi and Messerschmitt, pipeline interleaving and block processing of recursive filters, IEEE Trans. ASSP 1989; scattered look-ahead). This is the canonical hardware treatment of "how to start a recursion on a block". The positioning should explain why the nonlinear |y - b| scale recursion falls outside it. That is the actual technical reason exact block decomposition fails, but the paper argues it only via sliding-window aggregation [36], [37].
- Hardware CFAR detectors (FPGA/ASIC CA-, OS-, GO-CFAR), which use guard cells and lagging reference windows exactly to avoid self-masking. The paper cites CFAR theory [1], [2], [24] but no CFAR hardware.
- MCU-side filter accelerators that are the realistic alternative to a custom read-path block, for example the STM32G4 FMAC filter unit or the TI MSP430FR LEA. Also DSP-capable MCUs at higher clocks than the 64 MHz Cortex-M4 assumed.
- Always-on audio/event-detection ASICs (VAD, keyword spotting, biomedical spike or seizure detectors) in JSSC/TCAS-I/TBioCAS. These set the power expectations for such a datapath. Only one detector circuit is cited [18].
- Computational-storage work is cited, but only data-centre SSD systems [7]-[12]. None is an FPGA or ASIC operator design with reported cost.

**Fit.** There is no comparison table against prior hardware, which TCAS-I effectively requires. Of the twelve pages, roughly five are detection statistics, registered-test bookkeeping and data-set descriptions (Secs. VI, VIII-B to VIII-D). The paper therefore reads as a sensor-network/detection-methodology study with an accelerator attached, not as a circuits-and-systems paper. In its present form I would expect an editor to question scope.

## 3. Major issues (most severe first)

### M1. The accelerator's own numbers do not establish an energy (or clear speed) advantage over a credible MCU baseline, and the paper uses two different Cortex-M4 models.

- **What is wrong.**
  - Sec. III gives the Cortex-M4 cost as "at least 61-94 k cycles ... (a static bound ... with and without SIMD; 0.96-1.47 ms at 64 MHz)" (also X83). The "2.6 to 47 times" compute-bound claim in the abstract rests on this model.
  - Table I and Table IV instead use 156-199 k cycles (2.4-3.1 ms, 24-31 uJ). The 17-22 min scan time and 22-39 % budget for the Cortex-M4 (Table I, X80, X95) come from this second model.
  - With the paper's own optimistic M4 bound and its own 156 pJ/cycle, the M4 costs 61-94 k x 156 pJ = 9.5-14.7 uJ per page and scans the night in 421,875 x 0.96-1.47 ms = 6.8-10.3 min.
  - The sky130 datapath costs 10.2-11.8 uJ per page (Table I) or 9.2-10.9 uJ per page (Sec. VII). So on the paper's own optimistic M4 figure there is energy parity and a 2.6-7x (not 7-25x) scan-time advantage.
  - Even with the pessimistic M4 model, the paper itself reports that the post-layout datapath makes the scan "only 1.4-1.6 times cheaper than the Cortex-M4 estimate" (Sec. VII; X95: "energy bounds the number of re-queries about equally for the post-layout datapath and an optimized Cortex-M4").
- **Contributing factors.**
  - The sky130 power is 79 % activity-independent with no clock gating (76.0 mW total, X90).
  - Table I's sky130 row assumes "idle clock gated", which the as-built design does not implement. X80 gives the ungated per-page energy as 9.7-24.6 uJ at reads of 129-376 us, so the 32 MHz-QSPI scan-energy row is optimistic for the design as built.
  - The "45 nm estimate" (1.2 uJ/page, Horowitz per-operation energies) is about 10x below the post-layout figure. It nonetheless supplies the low end of every headline range ("9-28 %", "7-16 J").
  - The M4 is never measured. It is a static instruction-timing bound or "instruction counts of compiled C" at 64 MHz. No MCU with a filter accelerator, and no faster MCU, is considered.
- **Why it matters.** The paper's premise (R5: firmware is compute-bound, so the recursion must be in hardware) and the claimed service-level benefit both rest on this comparison. As written, a reviewer cannot tell whether the accelerator is needed.
- **Revision.**
  1. Use one Cortex-M4 model throughout. Preferably measure it on a real board (any Cortex-M4F development board with the same C code, plus a CMSIS-DSP/SIMD version) with measured current.
  2. Add an MCU-with-filter-accelerator baseline (FMAC or LEA class) and a higher-clock MCU.
  3. Implement clock gating (or at least an idle-gated, power-gated SRAM macro mode) and re-run the X90 activity-based power. Report the energy per page that this design actually achieves.
  4. Drop the 45 nm Horowitz estimate from headline ranges, or label it clearly as a lower bound.
  5. Recompute Table I, the abstract and the introduction from these numbers. If the datapath does not beat the best MCU on energy, say so and rest the case on latency (the session SLO), with a measured baseline.

### M2. The hardware evaluation lacks the depth TCAS-I expects: no area/power breakdown, no comparison table, no read-path timing, and an over-provisioned datapath never explored.

- **Area and power breakdown.**
  - The sky130 "logic" of 0.772 mm^2 holds 8,966 flip-flops (X89) and includes PACT, an "earlier page-local estimator that appears here only in Table V", plus the event FIFO and the coefficient/location tables mapped to flops.
  - The paper gives no split between FIR, statistics, slots, PACT, FIFO and bus interface, so the cost of the contribution (the slots, the stagger, reverse replay) cannot be separated from unrelated logic.
  - X89 itself notes logic was +47 % above the earlier X73 estimate because the small arrays became flops.
- **No state-of-the-art comparison table.** Prior event-detector circuits, computational-storage operators and MCU accelerators are not compared on area, power, energy/sample, throughput or technology.
- **Read-path concurrency is assumed, not designed or shown.**
  - Table I's scan time assumes "stages pipelined, so the slowest stage sets it".
  - The architecture has one 4 KB page buffer (Fig. 1). The first pass is written by DMA from a flash emulator, and passes 2 and 3 replay the same buffer.
  - The paper never shows how the next page's QSPI transfer overlaps the current page's replay passes: a second buffer, the NAND cache register, or streaming pass 1 off the wire. Without that, the per-page time is closer to read + replay than to max(read, replay).
  - The 6,079-7,146 "board cycles" include the emulator's DMA, which is not a QSPI timing. The QSPI read port (X88, 16,468 clocks per page in simulation with a behavioural flash model) is in the ledger but is neither integrated nor cited in the main text.
  - A cycle-level timeline per page (DMA/transfer, P1, P2, R, P3, firmware writes of the start state) is needed.
- **Datapath provisioning.**
  - 38 DSP slices and a pass of 1,024 clocks per 2,048 samples imply a two-samples-per-clock FIR.
  - R5 only requires processing within one page read: 6,450 cycles at 50 MHz for the fastest read, 18,800 for the slowest (X83).
  - The paper folds the cheap part (the 32-bit state update; -21 % LUT on the FPGA but -4.7 % silicon) while leaving the expensive FIR fully parallel.
  - An area-time exploration of the FIR and statistics passes against the read time is the obvious architecture study and is missing. It might also cut the activity-independent power.
- **Revision.** Add (i) a per-block area and power table for the parallel and folded sky130 builds, with PACT excluded or listed separately; (ii) a comparison table against prior hardware; (iii) a page-level timing diagram for real QSPI with the overlap mechanism, measured with the X88 port in the full SoC; and (iv) an FIR/statistics folding sweep showing the minimum-area design that still meets R5 at 104 and 32 MHz QSPI.

### M3. Inconsistent and stale numbers between abstract, text, tables, supplement and result files.

Each item below was checked against the repository. Taken together they undermine confidence in the reported figures:

1. **Cortex-M4 cycles:** 61-94 k (Sec. III, X83) vs. 156-199 k (Table IV; Table I via 2.4-3.1 ms; X80). See M1.
2. **Daily-budget share for firmware scans:** "22-54 %" (abstract-level claim in Sec. I and Sec. III) vs. Table I's firmware rows, which span 22-62 % (RV32IM 50-62 %, optimized RV32IM 35-48 %, Cortex-M4 22-39 %).
   - X80 shows that 22-54 % is the 104 MHz-QSPI range only.
   - The datapath's "9-28 %" spans both flash speeds and both energy models.
   - The two ranges are therefore not comparable.
3. **"Even with optimized code ... a morning scan takes 17 to 65 minutes" (Sec. I):** 65.5 min is the unoptimized RV32IM (Table I). The optimized RV32IM is 42.6 min.
4. **Extra cost of two-page lookback for a one-page query:**
   - Sec. III: "0.4 ms and 35 uJ".
   - Sec. VIII-E: 16.0 -> 40.6 uJ (+24.6), and "lookback adds ... 25.1 uJ (L = 2)".
   - X80 Q2: 0.20 -> 0.60 ms, 27 -> 80 uJ (+53).
   - X95: 0.38 -> 0.93 ms (+0.55 ms).
   - "One-page query takes ... 0.4 ms on the datapath" (Sec. III) also disagrees with X80's 0.20 ms.
5. **Datapath energy per page in sky130:** Table I gives 10.2-11.8 uJ and Sec. VII gives 9.2-10.9 uJ. The difference is presumably the 0.94 uJ of core energy, but neither place says so. X90's derived figure is 13.1 uJ at 172 us.
6. **Table IV FPGA cost (4,670 LUT, 3,649 FF, 1.21 ns slack, 57 mW vectorless) is not the final design.** The v4 bitstream with the programmable stagger and STA/LTA lane, which is the one claimed bit-exact in 284 of 284 runs (Sec. VIII-F, X94), is 5,528 LUT / 3,832 FF / 38 DSP / 1 RAMB36 at WNS 1.254 ns (hw/vivado/reports_v4/utilization_hier.rpt, timing_summary.rpt).
   - "Of which the two extra state slots +1,353 LUT" (Table IV) also disagrees with the out-of-context +1,168 LUT (m = 1 to 3; 3,708 to 4,876, Sec. VII/X85) without explanation.
7. **RV32IM firmware cycles:** 465,782 (Sec. III) vs. 465,643 (Table IV, X83).
8. **Folded timing:** "178 instead of 137 us" uses simulation cycles (8,894 vs 6,844, X87). For the same configuration the board figure elsewhere is 6,506 cycles (130 us).
9. **Ledger coverage:**
   - The text says "The supplement lists every registered test with its rule, criterion and verdict", and the supplement header repeats it.
   - X80, X92, X93, X94 and X95 are cited in the main text with "predictions fixed" (X92: LUT <= 488 not met; X94: resource prediction met; X95: numeric predictions), yet they have no ledger rows.
   - Conversely, X88, X89, X90 and X85 appear in the ledger but the main text does not cite them by ID.
10. **Abstract overclaims relative to the results.**
    - "Per-page normalization loses about half of the calls": 0.22 vs 0.41 is 46 % of the calls lost, but 0.21 vs 0.34 is 38 %, and the second test's interval ends at -0.001 with sign-flip p = 0.06.
    - "Two-page lookback matches the stateful detector there": on BirdVox the registered equivalence within 0.05 was not shown in either test (X55 C1′ +0.046, -0.017 to +0.109; Sec. VIII-C: "equivalence within 0.05 is not shown").
    - "and on seven independent recorders": these are the seven of sixteen units that passed feasibility, in a test whose primary criterion was not judged. In two of them (cod) lookback and the stateful detector picked the same configuration, mostly at Ts = 512, "where the two starts nearly coincide by construction" (Sec. VIII-C).
- **Revision.** Regenerate every number from one script per table. Update Table IV to the v4 build (or report both, labelled). Make the ledger complete, or stop claiming it is. Rewrite the abstract to match the statistical outcomes.

### M4. The accuracy evidence is narrow and largely inconclusive, and the reference itself is a weak detector.

- **Narrow natural-data base.** The natural-data support for the page-local loss comes from one night of six units of one data set (BirdVox). Both confirmatory samples are fresh segments of the same recordings (supplement header). On independent data:
  - right whale: not evaluable (X67);
  - fin whale: not testable (X68);
  - Antarctic blue whale: inconclusive (X72); smoke test showed no loss (SM10, SM11);
  - Baltic flight calls: not testable (X57);
  - 16-unit test: primary not judged, 7 of 16 feasible (X75);
  - second confirmatory test: not run (X76);
  - forest gunshots: showed no loss (SM3).
  The pooled 20-unit effect (-0.054) is post hoc. On the seven design signals the page-local byte ratio interval includes 1 (1.20, 0.98-1.48), and only the bootstrap excludes it.
- **Weak absolute performance.** At the operating point used for every claim (ten times the true-event bytes), the stateful running mean reaches recall 0.41/0.34 with precision 0.05-0.07 on flight calls. A practitioner would not deploy a flight-call detector at this level. Relative differences between start strategies of a weak amplitude detector may not carry over to the detectors a host would actually configure.
- **Moving reference.** The reference changes between "stateful, cold start, scored from page W = 16", "page-scoped stateful", and "registered" vs. "held-out interpolated" metrics. Ts = 8,192 is admittedly not converged at W = 16. R6 ("a page's decisions equal those of the same detector run as a stream over the whole log") cannot be met by any bounded-read option, as Observation 1 itself states. So R6 is not a requirement but the accuracy target, and the requirements list is internally inconsistent.
- **Unverifiable registration.** The "registered" rules were committed to a private repository (Sec. IX). That provides no verifiable pre-registration for reviewers or readers.
- **Revision.**
  1. Reduce the accuracy claims to what was shown: a page-local loss on one BirdVox night; lookback within the intervals reported, with equivalence not shown on BirdVox.
  2. State R6 as an objective, not a requirement.
  3. Justify the running-mean detector as a realistic host-configured workload, or add a second, stronger configurable detector to show the start-state effect persists.
  4. Either deposit the rules with a public time-stamped registry, or drop the "registered" framing in favour of a conventional held-out protocol described once.

### M5. Presentation is not at TCAS-I standard: tables overflow, the paper reads as a lab ledger, and the architecture is under-described.

- **Layout.**
  - Table I's last column ("scan energy (budget)") overprints the first lines of Sec. IV on p. 3.
  - Table II's last column ("Recall at 10x (Bir...") runs off the page on p. 5.
  - Table III overprints the right column on p. 6.
  - The LaTeX log reports overfull hboxes of 69.8 pt, 67.9 pt and 21.1 pt.
  - The running header still reads "DRAFT, 2026-12-01".
  - A repository path ("results/T1_selfmask.md") appears in the Table III caption.
- **Prose.**
  - About 40 ledger IDs (X55, X62, X81, SM6, ...) and workflow terms ("smoke test", "no-go", "feasible units", "page-scoped") appear in the main text.
  - Sentences routinely carry three to five parenthetical intervals.
  - Sections VI and VIII mix analysis, post hoc readings and protocol details.
- **Architecture description.** The architecture, which should be the core of a TCAS-I paper, gets one block diagram (Fig. 1) with five text boxes. Missing are:
  - the four-stage pipeline;
  - the slot register and update-lane structure;
  - the control FSM and register map;
  - the stagger scheduling c(k) = s*floor((k - L)/s) as hardware;
  - the folded-unit schedule;
  - a timing diagram.
- **Revision.**
  - Fix the floats.
  - Move the ledger, the negative or inconclusive tests and most statistics to the supplement.
  - Add a detailed microarchitecture figure, a pipeline/timing figure and a cost breakdown.
  - Give the algorithmic insight about one page and the hardware at least five.

### M6. The theoretical part does not carry the claims it is presented with.

- Observation 1 follows directly from R2 and R3 together with the IIR's infinite memory.
- Proposition 2 is a standard contraction bound.
- Proposition 3 only applies at event shares (rho near 0.5 at Ts = 8,192) that natural events in the evaluation never reach (Sec. VI Checks; X79: "the share prediction of Proposition 3 was not supported").
- Heuristic C is explicitly "not a corollary". Its registered third prediction was inconclusive (X81 H-E, 1.64x vs predicted 2x).
- The authors state the analysis was "derived after the experiments" and "does not predict the size of a loss".

For TCAS-I readers this section adds length without design leverage.

- **Revision.** Keep Proposition 2, because it gives the L-vs-error design rule the hardware uses. Make it quantitative for the Q.16 datapath: the rounding floor and the L needed for a given decision-margin distribution. Shorten or move Proposition 3 and Heuristic C to the supplement.

## 4. Minor issues

1. Index Terms list "NAND flash", but no NAND device was used: the board reads a flash emulator, and the QSPI port is simulated with a behavioural model (X88).
2. Sky130 caveats should appear wherever the sky130 numbers are used (Table I, abstract):
   - PDN shorts at the SRAM macro (521 PSM-0043 violations, X89), so the layout is not clean;
   - IR drop not analysed;
   - zero-delay gate-level power from one short synthetic test (unit test 87, 8 pages);
   - compiler-model SRAM power, a constant 18.0 mW.
   At present they appear only in Limitations.
3. The FPGA board power (26.1 mW increment over a polling core) and the sky130 power (76 mW) are not reconciled. State what fraction of the sky130 power is the SRAM macro clock (18 mW) and what a gated macro would draw.
4. PACT is part of the measured and placed design (Tables IV and V) but is described in one clause. Either describe it or remove it from the cost numbers.
5. Table II mixes simulated (8,894, folded) and board cycles in one column; mark them consistently.
6. Fig. 3's y-axis runs to 1.5 for recall, which is bounded by 1.
7. Fig. 2 uses a log x-axis with irregular ticks (1, 1.5, 2, 3, 5, 17, 34) and does not explain how "restart every K" maps to a pages-read value.
8. The definition C = sqrt(pi/2) is described as "turning a mean absolute deviation into a standard deviation". The threshold uses kCs, so say explicitly that k is in standard-deviation units of a Gaussian background.
9. "Comparable to a page read" (Sec. VII, energy) needs the comparison stated: 9.2-10.9 uJ vs 9.7-31 uJ per read.
10. The STA/LTA lane's +857 LUT (+17.6 %) is attributed to six 34-bit barrel shifters. Restricting shifts to a small set, or using a shared shifter in the folded build, is the obvious optimisation and should be at least discussed.
11. The data availability statement ("will be released with the final version") and "rules fixed in a private repository" should be replaced by an anonymised artifact link for review.
12. The 27 kJ battery and 74 J/day budget, and the BLE energy per bit (21.4 nJ with DLE in Sec. III vs 14-19 nJ "at the PHY rate" in Sec. VIII-E), should be reconciled or explained once.
13. Reference [12] (NVMSA 2025) and the datasheet references should give access dates or versions consistently. [29] lists "v1.1 and 3.0".

## 5. Decision probabilities

| | Reject | Major revision | Minor revision | Accept |
|---|---|---|---|---|
| If submitted now | 60 | 34 | 5 | 1 |
| If M1-M3 were resolved | 25 | 52 | 20 | 3 |

**Rationale.** As submitted, the combination of thin circuit novelty, the authors' own near-parity energy result against an MCU estimate, missing hardware comparison, overflowing tables and numerous numeric inconsistencies would most likely draw a reject (scope and contribution) or a reject-and-resubmit. Resolving M1-M3 would turn it into a defensible architecture paper with a clear latency case. Scope concerns and the inconclusive independent-data evidence (M4) would still keep it at major revision.

## 6. The single change that would most increase acceptance odds

Rebuild the hardware case around a fair, measured baseline and a complete implementation evaluation. That means:
- one measured MCU baseline (Cortex-M4F with CMSIS-DSP, plus an MCU with a hardware filter accelerator);
- a clock-gated sky130 implementation with per-block area and power, excluding PACT;
- a real QSPI page-timing diagram showing the read/process overlap;
- a state-of-the-art comparison table.

Then state honestly whether the gain is energy or latency. At present the paper's own numbers (1.4-1.6x energy vs an estimated Cortex-M4, and parity against its optimistic 61-94 k-cycle M4 bound) leave a TCAS-I reader unconvinced that the accelerator is needed. Everything else in the paper depends on that question.
