# Review J9 (architecture reviewer, TCAS-I): "A Flash Read-Path Event Detector with State Lookback for Archival Sensor Nodes"

Manuscript: paper/journal/main_tcas.pdf (12 pp., header "DRAFT, 2026-12-01"); supplement: paper/journal/supplement.pdf (ledger of registered tests). Hardware claims were cross-checked against results/T2_bench_page.md, results/X87_folding.md, results/X89_sky130_pnr.md and results/X90_activity_power.md.

## 1. Summary

The paper looks at archival sensor nodes that store raw signals in NAND flash and must answer event queries whose detector configuration (filter, time constants, threshold) is chosen after recording. Detection must therefore run on the flash read path. The authors argue that a recursive detector (an adaptive running mean of baseline and scale) answers a page differently depending on where the read started. They argue that a start state "exogenous" to the page's events (bounded lookback over L earlier pages) is what restores decisions, not convergence of the state. A start from the page's own statistics ("page-local") lets an event raise its own threshold. The accelerator implements both options around a 4 KB page buffer, using three replicated "state slots" with a programmable stagger, a keep bit and a reversed-replay mode. It is shown bit-exact in full-SoC RTL simulation and on an Artix-7 board, and is placed and routed in sky130 (0.772 mm2 logic plus a 0.722 mm2 SRAM macro, 76 mW from gate-level activity). Accuracy evidence comes from seven design signals with injected targets and from BirdVox flight calls (two registered tests, six recorders, one night): page-local detection loses about 0.13-0.19 recall at a 10x byte budget, and two-page lookback is near the stateful detector. Tests on other independent recordings were inconclusive, not judged, or secondary.

## 2. Novelty and significance for TCAS-I

**What kind of paper it is.** Most of the paper's weight lies in a detection/algorithm argument (Sections IV-VI, VIII-B to VIII-D) and in a pre-registered statistical evaluation, with a small accelerator attached. The circuits and systems content is roughly 1.3 pages:
- Section VII
- Table IV
- the hardware sentences in VIII-E/F

The architectural mechanisms are:
- a one-page SRAM replay buffer
- L+1 copies of a ~135-flip-flop state register sharing one filter
- a reverse-read address mode
- a keep bit
- time-multiplexing ("folding") of a small update unit

Each is a standard, competent RTL technique. The one architecturally interesting generalisation is the programmable stagger. It unifies m = L+1 replicated window state ("Glacier" [20]) and the two-state overlapped auxiliary filter of tail-canceling IIR [21]. It is a neat observation but is presented in one paragraph, with no timing diagram, control description or formal cost model beyond Table II.

**Novelty of the analysis.** The analysis in Section VI is, by the authors' own admission (Section IX, "Limitations"), made of standard parts:
- a window argument
- a first-order contraction lemma
- CFAR-style self-masking

It was also derived after the experiments.

**Closest prior work and positioning.**
- In-storage/computational storage ([7]-[12]) and sensor archival storage ([4], [5], [27]) are cited and the gap ("no adaptive detector configured at query time over archived pages") is stated. That gap is narrow and partly self-defined by requirement R1.
- Glacier [20] and tail-canceling IIR [21] are positioned adequately as the two ends of the stagger family.
- Missing: the TCAS/TASSP literature on block and parallel processing of recursive filters. This includes Parhi and Messerschmitt's look-ahead/block-processing work for pipelined and parallel IIR filters (IEEE TASSP, 1989) and the overlapped-block / truncated-transient IIR methods it spawned. That literature is the natural circuits-community reference for "starting a recursion L blocks early so the initialisation transient decays" and for trading replicated state against latency. Only GPU recursive filtering [34] and a parallel time-series arXiv paper [23] are cited.
- Missing: hardware event-detection front-ends (always-on acoustic/voice activity detectors, biosignal detectors) as a comparison point for energy per sample. Only one such design [18] is cited, and the paper has no comparison table against any prior accelerator.
- Missing: the commodity alternative. MCUs with on-chip filter accelerators (e.g., the FMAC unit of STM32G4 parts) would remove most of the firmware FIR cost that motivates the accelerator (Section III, Table I).

**Significance verdict.** As submitted, this reads as an application/algorithm study on detector start states, with a modest accelerator as the vehicle. A TCAS-I reader will look for an architecture whose cost/benefit is quantified against alternatives and prior art. The hardware evidence that would carry that (energy per page in silicon-representative conditions, and a comparison with an MCU or other accelerators) is the weakest and least consistent part of the manuscript (see Major 1-3).

## 3. Major issues (most severe first)

**M1. The headline cycle count belongs to a different detector and setup.** The abstract (p. 1), the first contribution bullet (p. 1-2) and Section III (p. 3) state that the accelerator "processes a page in 8,601 cycles at 50 MHz (flash-bound)". The abstract places this beside "bit-exact ... on an Artix-7 board". The source of 8,601 (results/T2_bench_page.md) is a different measurement:
- It is the per-page cycle count of PACT, the earlier page-local estimator that the paper says "appears here only in Table V" (p. 6).
- It was measured on the buffered accelerator in Verilator simulation on four synthetic pages.
- That file says the buffered design "has not run on the board".

None of the running-mean figures in Table IV is 8,601:
- board, one-page query: 8,951 (L=0) / 10,018 (backward start) / 16,430 (L=2)
- board, 32-page query per page: 6,079 / 7,146 / 6,506
- simulation, L=2 slots: 6,844 cycles (137 us, X87)

The 172 us page time derived from 8,601 cycles then feeds three other figures:
- Table I ("Detection, datapath (meas.) 172 us")
- the scan-time column
- the sky130 energy "13.1 uJ per 172 us page" (p. 7)

Why it matters: the first number a reviewer checks is wrong in kind, and the energy-per-page figure inherits the error.

Revision: report cycles per page for the running-mean modes the paper is about, separately for one-page and contiguous queries, board versus simulation, and recompute every quantity derived from 172 us.

**M2. The post-layout power contradicts the energy story; the energy model was not updated.** Section VII (p. 7) reports 76.0 mW from gate-level activity of the routed sky130 netlist. The breakdown (X90):
- 79 % is clock tree, flip-flop clock pins and the SRAM macro
- there is no clock gating
- the result is 13.1 uJ per page

The rest of the manuscript still uses a 45 nm per-operation estimate of 0.25 uJ per page (X90 "Derived"; Table I "Datapath: 45 nm estimate plus waiting core", 1.2-1.3 uJ). That estimate is 52x lower than the post-layout figure. Consequences:

(a) **Table I and the introduction's scan energy are understated.** The "9-22 % of the daily budget" claim (abstract-level message, p. 1, p. 3) rests on the 45 nm estimate. Substituting 13.1 uJ plus 0.94 uJ of core gives about 12.4-21.4 J per night, i.e. 17-29 % of budget. That overlaps the Cortex-M4 firmware row (17-29 J, 22-39 %).

(b) **The M4 lower bound is no worse than the accelerator.** Section III gives a static Cortex-M4 lower bound of 61-94 k cycles per page. At the paper's own 156 pJ/cycle that is 9.5-14.7 uJ per page, no worse than the sky130 accelerator's ~14 uJ. The energy advantage over a SIMD MCU is therefore not established. Only the latency advantage (about 4-8x) survives.

(c) **Idle-but-clocked power is not counted.** The paper argues the scan is flash-bound. Without clock gating, a 76 mW accelerator that waits for a 376 us page read (32 MHz QSPI) burns about 28 uJ per page, not 13.1. Over a 2.6-min flash-bound scan that is about 12 J.

(d) **The radio break-even analysis omits accelerator energy.** Section VIII-E (e* = 29 nJ/bit, rankings over BLE / 802.15.4 / LoRa, energy per detected call 22.5 vs 37.6 mJ) excludes the accelerator's own energy (Table IV note: "the accelerator's own energy is excluded"). L=2 processes three pages per one-page query, so at 13.1 uJ per processed page it adds about 26 uJ. That is comparable to the 24.6 uJ of extra flash energy and shifts every break-even point.

(e) **A direct internal contradiction.** Section VIII-E (p. 11) says "an ASIC datapath would draw a small fraction of these FPGA figures" (26 mW incremental on the FPGA), while the sky130 result is 76 mW.

(f) **13.1 uJ is a product, not a measurement.** It is 76 mW multiplied by the (wrong, M1) 172 us. The X90 test itself is an 8-page synthetic unit test (517.6 us, 39.3 uJ) whose workload differs from a full 2,048-sample page with DMA.

Revision:
- Add clock gating (the sky130 library has integrated clock-gate cells) and an idle/sleep state.
- Measure energy per page on a representative full-page workload (one-page and contiguous, L = 0 and 2) from routed-netlist activity.
- Rebuild Table I, the abstract claims, and the Section VIII-E break-even analysis with that number, including accelerator energy in every option.
- Either show an energy advantage over a measured MCU baseline, or reposition the contribution as latency/throughput.

**M3. The architectural contribution is thin, under-specified and not compared with prior art.** Section VII is the architecture section of a TCAS-I paper, but it gives:
- no block-level datapath diagram (Fig. 1 is a five-box concept sketch)
- no pipeline or bit-width description beyond "four pipeline stages ... Q.16 ... eight fraction bits"
- no slot control FSM
- no timing diagram of the stagger/slot hand-over
- no per-block area or power breakdown

Specific gaps:
- **No area breakdown.** The 0.772 mm2 sky130 logic and the 4,670-LUT / 38-DSP FPGA figure (Table IV) both include PACT, which the paper does not use. The sky130 build also turns the event FIFO and coefficient/location tables into 8,966 flip-flops (X89), so the reader cannot attribute area to the FIR, the slots, the FIFO, PACT and the bus interface.
- **Folding targets a small block.** The paper's "third axis" folds the slot update unit, which saves only 4.7 % of silicon (p. 7). The obvious larger levers are not explored: the 16-tap FIR (38 DSPs, most of the toggling logic), clock frequency or voltage matched to the flash rate, and storing small tables in latches/SRAM.
- **No comparison table** of area, power, energy per sample and technology against any prior accelerator or MCU-with-filter-accelerator. The paper's own numbers give about 6.4 nJ per sample (13.1 uJ / 2,048), which needs to be put in context.
- **No baseline beyond fixed lookback.** The slot design is evaluated only against "keep bit" and fixed-L variants (Table II, Section VII).

Revision:
- Add a datapath figure, a slot/stagger timing diagram, and a per-block area/power table for both FPGA and sky130 (with PACT removed or itemised).
- Add a comparison table against an MCU with a hardware filter unit and against published low-power event-detection front-ends.
- Explore the dominant cost (FIR and SRAM), not only slot folding.

**M4. The ASIC numbers are not sign-off quality and the abstract does not say so.** The abstract states "placed and routed in a 130 nm process, meets 50 MHz with 0.772 mm2 of logic" without qualification. The supplement and Section IX disclose the following:
- 521 PDN shorts at the SRAM macro's ground pins (X89 Q1 "partly met"); IR drop not analysed.
- Typical corner only.
- Zero-delay simulation without glitch power, on one short test.
- The SRAM power (18 mW, constant) and area (0.722 mm2, 47 % of placed area) come from an OpenRAM compiler model.
- Logic area exceeded the authors' own registered prediction by 47 % (X89 Q2 "not met").

The conclusion that "the page buffer that any replay design needs dominates the silicon" (p. 7) depends heavily on OpenRAM's density and power. Foundry SRAM would be much smaller.

Revision:
- Fix the PDN; report slow-corner timing and IR drop.
- Qualify the abstract ("post-layout estimate, open PDK, compiler SRAM").
- Give a sensitivity of the area/energy split to a foundry-class 4 KB SRAM.

**M5. The performance requirement R5 is violated at the fast-flash end, and the latency story is inconsistent.** R5 ("processing a page takes no longer than reading it", p. 3) and the "flash-bound" claim (abstract) need the datapath faster than a 129 us quad-SPI 104 MHz read. Several figures do not meet that:
- Section III's own 172 us exceeds it. Table I's datapath scan time is 1.2 min, against 0.9 min for the flash.
- The backward-pass start in a contiguous query is 7,146 cycles (143 us).
- A one-page L=2 query on the board is 16,430 cycles (329 us).

X88 also shows the paper's own QSPI read port taking 16,468 clocks (329 us) per page in simulation. The board reads a DMA flash emulator, not NAND, so end-to-end read-path latency with a real flash interface was never measured.

Revision: state per mode whether the datapath keeps pace with each flash configuration, and report at least one end-to-end measurement with the real QSPI port or a NAND part.

**M6. The abstract and contributions overstate the accuracy evidence relative to Section VIII and the supplement.**
- **BirdVox equivalence.** The abstract says two-page lookback "matches the stateful detector there [flight calls]". Both registered BirdVox equivalence tests were not shown (X55 C1′: +0.046, −0.017 to +0.109; X62; Section VIII-C "equivalence within 0.05 is not shown").
- **Independent recorders.** The "seven independent recorders" equivalence comes from a secondary criterion of a test whose primary criterion was not judged (7 of 16 units feasible; X75). The text itself notes two caveats: two cod units chose the same configuration, with Ts = 512 where the starts nearly coincide, and 17 of 42 folds exceeded the budget.
- **Overall pattern.** The positive natural-data evidence is one night of six BirdVox units. Every replication on other data was inconclusive, not testable, not evaluable, or contrary to prediction: X57, X67, X68, X72, X75 primary, SM3, SM10.
- **Practical use.** Precision is 0.03-0.07 for all detectors (Section VIII-C). For a TCAS-I audience this raises whether a running-mean energy detector at recall 0.4 / precision 0.06 is a deployable workload at all.

Revision:
- Make the abstract match the ledger.
- Justify the detector choice against learned detectors (or show the architecture serves them).
- Move the statistical ledger detail to the supplement, so the main text carries one clear accuracy result and the hardware.

**M7. Presentation does not meet journal standards.**
- **Layout.** Table I (p. 3) and Table III (p. 6) overrun their column into the adjacent text, so the columns physically overlap. Table II (p. 5) is wider than the page: its last column header is truncated to "Recall at 10× (Bir".
- **Density.** The prose is extremely dense. Many sentences carry three or more confidence intervals, and internal ledger codes (X55, X62, SM6, X81...) appear throughout.
- **Section order.** The order (analysis before architecture) buries the circuits contribution.
- **Draft markers.** The header reads "DRAFT".
- **Verifiability.** "The rules were fixed in a private repository" (p. 12) and "will be released with the final version" undercut the pre-registration claims the paper leans on.

Revision: fix the floats, restructure around the architecture, and make the rule repository (with timestamps) available to reviewers now.

## 4. Minor issues

1. **Cortex-M4 cost, two inconsistent estimates.**
   - Section III: 61-94 k cycles, 0.96-1.47 ms at 64 MHz, the basis of "2.6-47x".
   - Table I and Table IV: 156-199 k cycles, 2.4-3.1 ms, 24-31 uJ, the basis of "17-22 min" and "22-39 %".

   With 156-199 k cycles the lower end would be about 6.4x, not 2.6x. Use one estimate, preferably measured.
2. **RV32IM firmware cycles.** Section III gives 465,782 and 72.7 uJ (Table I); Table IV gives 465,643 and 72.6 uJ. Table I labels RV32IM figures "(meas.)" while Table IV labels them "(sim.)".
3. **Table I "Detection, datapath (meas.) ... 1.2-1.3 uJ".** The energy is a 45 nm estimate plus core energy, not a measurement.
4. **Extra-read cost of two-page lookback, three values.** "0.4 ms and 35 uJ" (Section III); 24.6 uJ (40.6 − 16.0) and "25.1 uJ (L = 2)" (Section VIII-E).
5. **BLE energy per bit, two values.** 21.4 nJ (Section III) vs 14-19 nJ (Section VIII-E). State which includes DLE/protocol overhead and use it consistently.
6. **FPGA LUT counts, two baselines.** The out-of-context three-slot accelerator is 4,876 LUTs (Section VII), more than the in-context full datapath including PACT in Table IV (4,670). The "+1,353 LUTs for two extra slots" (incremental synthesis) differs from the out-of-context +1,168. State which baseline each comparison uses.
7. **FPGA power estimate vs measurement.** The vectorless Vivado estimate for the datapath (57 mW, Table IV note) differs by 2x from the measured 25-30 mW increment. The board power baseline (core polling vs spinning) changes per-page energy by up to 9 % (3.15 vs 3.27 uJ). The datapath's share should be isolated (e.g., separate rail or XPE with SAIF from the board run).
8. **Folding energy.** "Folding raises the energy of the same test by 46 %" uses X90's test time ratio of 1.63. The per-page cycle ratio is 8,894 / 6,844 = 1.30, which would give about 1.16x at 68/76 mW. Explain which applies to a real page.
9. **Proposition 2.** It is a standard contraction bound. Present it as a lemma, and drop "Proposition 3 ... arbitrarily strong events" from the conclusion headline, since Section VI shows real calls (share about 0.06) lie far from that regime.
10. **BirdVox pages on the board.** These were not run on the board (Section VIII-F). The bit-exactness on board rests on design signals only.
11. **Missing definitions.** "Page-scoped stateful detector" and "true-event bytes" should be defined where first used (Sections III/VIII-C), not by context.
12. **Fig. 2.** The x-axis mixes discrete read counts with a log-like spacing (1, 1.5, 2, 3, 5, 17, 34). State the scale and mark which points are reachable by the slot hardware.
13. **References.** Reference [29] lists two document versions ("v1.1 and 3.0"). Datasheet citations [28]-[31] should give exact revision and table/figure for each number used.
14. **Index terms** should include "fixed-point arithmetic" / "low-power digital design" if the paper is retargeted to TCAS-I. The current terms read as a storage/database paper.

## 5. Decision probabilities

If submitted now (reject / major revision / minor revision / accept): **60 / 35 / 4 / 1**

If the authors resolved Major 1-3 (correct cycle provenance; energy per page from clock-gated routed-netlist activity on a representative workload, propagated through Table I and Section VIII-E; full architecture description with breakdown and a prior-art/MCU comparison table): **30 / 52 / 15 / 3**

The residual reject mass reflects the venue fit concern (algorithm-heavy, small accelerator) and the narrow natural-data evidence (Major 6), which the top three fixes do not address.

## 6. The single change that would most increase acceptance odds

Rebuild the hardware evidence around a correct, silicon-representative energy and latency per page for the running-mean modes. That means a clock-gated sky130 build, power from routed-netlist activity on full 2,048-sample pages, one-page and contiguous queries, and accelerator energy included. Then present it in a per-block breakdown plus a comparison table against a measured MCU (ideally one with a hardware filter unit) and published event-detection front-ends. Without this, the paper's central system claim (the read path becomes flash-bound and cheap) is not supported by its own post-layout data, and a TCAS-I editor will view the contribution as an algorithm study.
