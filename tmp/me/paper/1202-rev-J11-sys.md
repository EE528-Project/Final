# Review J11 (systems): IEEE Sensors Journal, "Adaptive Event Detection on the Flash Read Path of Archival Sensor Nodes: Page-Local Normalization Versus State Lookback"

Reviewer stance: IEEE Sensors Journal (sensor systems, embedded sensing hardware, low-power nodes, event detection). Manuscript: paper/journal/main_sensj.pdf (9 pp.), supplement.pdf (ledger). Numbers checked against results/ (X32, X6b, X55, X62, X64, X64b, X66, X80, X81, X83, X85, X87, X89, X90, X91, X92, X93, X94, X95, X97), results/board_v3/E3_bitexact_v4.csv and hw/vivado/reports_v4/.

## 1. Summary

The paper looks at a sensor node that archives raw audio (or seismic data) in NAND flash. The host picks the detector configuration (filter, time constants, threshold) at query time, and the node runs an adaptive running-mean detector on the flash read path. The authors set three requirements: query-time configuration (R1), answers that do not depend on the query that contains a page (R2), and a bounded number of extra reads (R3). They argue that these make each page's answer a function of a bounded window of pages, so the remaining design choice is how the recursion starts on each page.

They compare a page-local start (that page's mean and MAD) with "bounded lookback", which starts the recursion L pages earlier.

- **Bird flight calls.** The data are BirdVox-full-night: six units, one night. In two pre-registered tests at a byte budget of 10x the true-event bytes, the page-local start loses 0.19 and 0.13 recall against a stateful detector (46 % and 37-38 % of its calls).
- **Cause analyses.** These include an oracle call mask against a matched random mask, an exogeneity surrogate, a self-censored start and a recursive STA/LTA variant.
- **Lookback.** Two pages of lookback come within about 0.05 of stateful recall in point estimate.
- **Hardware.** A read-path datapath (4 KB page buffer, reversed replay, three staggered state slots, optional folding, an STA/LTA lane) delivers lookback at q+L reads for a contiguous query. It is bit-exact against a reference model in RTL and on an Arty A7 board with a flash emulator. Post-layout sky130 estimates are given.
- **Workload analysis.** A night scan is claimed to run 5-11x faster than a statically bounded, optimized Cortex-M4 at similar estimated energy. Energy limits every design to about one rescan a day.

The manuscript is unusually candid about its limits, and the verification work is solid. However, three things weaken the case. The system-level energy case is not closed. The required read bound (R3), which creates the whole problem, is never justified with numbers against the obvious alternative (stateful detection with a converged warm-up). The detection evidence comes from a detector that barely works on its own task, measured on one night of six non-low-power recorders.

## 2. Fit and significance for IEEE Sensors Journal; closest prior work

**Fit.** Partial. The topic (in-node processing of archived sensor data, low-power nodes, event detection) is within scope. But nothing in the paper is a sensor system:

- no transducer, front-end or physical node is built or measured;
- the evaluation recordings come from single-board-computer recorders whose power supply "is not specified";
- the "node" of Section III is a datasheet model (W25N01GV NAND, nRF52840 BLE, 27 kJ battery);
- the hardware runs on an FPGA board that reads a flash emulator, not NAND;
- the ASIC figures are open-PDK post-layout estimates with a power grid that is not clean.

Sensors Journal readers will expect at least one end-to-end measurement on a real recorder or a real NAND part. In its current form the work reads as a computer-architecture / signal-processing paper (TCAS-I, TVLSI or IEEE Embedded Systems Letters would fit more naturally) that has been retargeted.

**Significance for sensor-system readers.** Moderate at best, as it stands.

- **Detection result.** "A detector restarted from a page's own statistics is biased by the events in that page" is the textbook CFAR self-masking effect, which the authors acknowledge [4], [20]-[22]. The new part is that it matters on the read path when configuration happens at query time.
- **Hardware result.** The hardware gives a latency gain only: about 1 min instead of 7-10 min per rescan, at about one rescan a day. The paper itself says no session lengths were measured. Point queries "need no accelerator".
- **Net.** A practitioner gets a design rule ("warm up two pages, do not restart per page") and a datapath whose benefit depends on an unmeasured service-level requirement.

**Closest prior work, and what is missing.**

- **Storage-centric sensor networks.** TSAR [1], Diao et al. [2], Capsule/Mathur [10], MicroHash/FlashDB/Antelope [5]-[7] are cited. PRESTO (Li, Ganesan, Shenoy, NSDI 2006) is missing. It pushes queries to archival nodes with model-driven processing and is the most direct predecessor of "the host queries the archive on the node".
- **Low-power acoustic recorders with on-device detection.** These are the actual deployed class of device for the motivating workload, and none is cited or compared:
  - AudioMoth (Hill et al., Methods Ecol. Evol., 2018);
  - Prince et al., "Deploying acoustic detection algorithms on low-cost, open-source acoustic sensors for environmental monitoring" (Sensors, 2019).

  These devices write to SD cards, where the page structure is hidden behind the card controller. That weakens the premise that a node can have a raw NAND read path to accelerate, and the paper must address it.
- **Adaptive normalization for flight-call detection.** Lostanlen et al., "Robust sound event detection in bioacoustic sensor networks" (PLoS ONE, 2019), and "Per-channel energy normalization: why and how" (IEEE SPL, 2019) study exactly the adaptive-normalization time constants and context adaptation on BirdVox. Only the original PCEN paper [23] is cited.
- **STA/LTA practice.** Withers et al. (BSSA, 1998), a comparison of recursive and windowed STA/LTA triggers, would be the natural citation beside [22].
- **Near-data processing** [11]-[16] and **partitioned recursions** [17]-[19], [25]-[29] are adequately covered.

## 3. Major issues (most severe first)

### M1. The read bound R3 that creates the problem is not justified, and the paper's own data show that a converged warm-up meets R2 exactly

**What.** Lookback with L = 2 is a warm-up of two pages, started from page statistics.

- The obvious alternative is a stateful detector warmed up for W pages until the decisions converge, which Table II lists as "1+W / q+W" reads.
- The authors' own page-agreement data (results/X32_warmup.md) show that, with page-scoped events and the 15-sample FIR history, W-page warm-up gives exactly the whole-log decisions on 100 % of pages:
  - W = 4 for Ts = 512 (the structure chosen in 40 of 74 folds);
  - W = 16 for Ts = 2048;
  - W > 32 for some Ts = 8192 settings.
- So in Q.16 the decisions coalesce, and a W-page warm-up does satisfy R2 at the decision level. Observation 1 ("no function of a bounded window equals the stateful answer") holds only in exact arithmetic, which the paper itself concedes ("stops at a floor set by its rounding").
- For a contiguous query, stateful-with-warm-up needs one state register and q+W reads: no slots, no stagger, no folding. The slot architecture is needed only because R3 caps the extra reads at 2 rather than about 17-32.

**Why it matters.** R3 is stated as "a small constant number of pages", and W is also a constant. The paper never shows that W = 17-32 extra reads is unacceptable, and its own numbers suggest it is acceptable:

- a one-page query takes 0.38 ms on the datapath and 0.93 ms with L = 2 (X95), so 20-35 reads take a few milliseconds, which is below one BLE connection interval;
- in X64 the per-query energy of "stateful, read to convergence" is 0.65 mJ against 0.25 mJ for L = 2. At 100 point queries a day that is 0.07 % of the 74 J daily budget;
- for the headline workload, a full-night scan, the warm-up overhead is 17-32 pages out of 421,875.

The central motivation for the hardware (Sections IV and VI) therefore rests on an unquantified requirement.

**Revision.**

- Add "stateful with converged warm-up W(Ts)" as a first-class baseline in Table II and in the cost tables (Table I, the point-query numbers), with its reads, latency, energy and page-agreement rate.
- State the query mix (point queries a day, query lengths) under which R3 = L+s-1 extra reads actually binds, and show that the slots win there.
- If no realistic mix makes R3 bind, reposition the contribution: lookback becomes a cheaper warm-up, and the slots become an optimization for short random-access queries.

### M2. The node's energy budget is not closed: recording, writes and sensing are left out of the budget that every service-level number is quoted against

**What.** Table I and Section III quote scan energy as a share of a 74 J/day budget (27 kJ/year), conclude that energy "allows about one" rescan a day, and decide the "energy is not the gain" argument on this basis. But writing the night itself is not counted:

- the authors' own model (results/X64b_write_vs_read.md) puts a 4 KB page write at 48.1 uJ typical (188 uJ datasheet maximum);
- 421,875 pages a night is therefore about 20 J (up to 79 J), i.e. 27 % to over 100 % of the daily budget, before the microphone, ADC and MCU run for 10 h;
- X64b's lifetime table (24 h recording, writes included, sensing excluded) gives 1.42 years, not "27 kJ over a year" with 74 J/day left for queries.

**Why it matters.** Every "share of daily budget", "rescans a day at 20 % of budget" and "sessions" claim depends on how much energy is left after recording, and that may be close to zero at 24 kHz. A Sensors Journal reviewer will check this first. The 1.73 GB/night archive also needs about 14 Gbit of NAND per night (Table I already concedes that a 1 Gbit part is priced), and the paper does not say how many nights are retained or what this means for the recorder's design.

**Revision.**

- Add rows to Table I for recording: front-end/ADC (a datasheet MEMS microphone plus ADC), NAND programming (from X64b) and MCU duty.
- Recompute the energy left for queries and the rescans per day, or state explicitly that the query budget is a separate allocation and justify its size.
- State the storage capacity and retention assumed.

### M3. The detection evidence comes from one night of six non-low-power recorders, with a detector that barely works on the task; the significance of "46 % of the calls" is therefore unclear

**What.**

- **Operating point.** At the selected operating point the stateful detector's precision is 0.06 and the page-local detector's is 0.03. Stateful recall is 0.34-0.41 (X55, X62).
- **Chance level.** The page-local recall is only +0.083 above random placement of the same event counts (X91). Per unit, page-local recall lies at or below the 95 % chance quantile in four of six units (results/X91_chance_baseline.md: unit 01 0.147 vs 0.206, 02 0.300 vs 0.300, 05 0.273 vs 0.364, 10 0.134 vs 0.134).
- **Replication.** The second registered test "replicated" the loss on a t-interval whose upper bound is -0.001. Its exact sign-flip p is 0.0625, so the two inference methods the paper reports disagree.
- **Population.** Both tests draw segments from the same six recordings and the same night as the exploratory analyses that fixed the operating point.
- **Independent recordings.** Here the primary test was not judged (7 of 16 units feasible), the page-local effect is -0.075 with a CI that includes 0, and the pooled post hoc -0.054 is a quarter of the flight-call loss.

**Why it matters.** The claim that matters to sensor-system readers is "page-level normalization loses events in practice". The evidence shows it for one weak amplitude detector, on one data set, in a regime near the detector's floor. No practitioner would deploy a detector with 6 % precision for flight calls; deployed pipelines use spectro-temporal detectors (for example BirdVoxDetect, or PCEN-based CNNs). It is open whether the start-state effect survives with a detector that works. The abstract's "46 % and 38 %" and "barely above chance" will read to many readers as "this detector is not useful", not as "page-local starts are harmful".

**Revision.**

- Repeat the primary comparison with at least one practically relevant detector whose adaptive normalization has the same start-state problem, such as PCEN-normalized band energy with a threshold, where precision at the operating point is useful (for example > 0.3).
- Add at least one data set recorded by genuinely low-power recorders (AudioMoth or SongMeter deployments exist with flight-call or bat annotations) at more than six units, or several nights.
- Report one inference method consistently: either t-intervals or exact sign-flip, not both with different conclusions.
- In the abstract, report the absolute recalls and precisions, not only relative losses.

### M4. The "similar energy" and "5-11x faster" claims in the abstract rest on an unimplemented feature, a mixed-technology comparison and a radio bottleneck that the abstract leaves out

**What.**

1. **Clock gating.** The sky130 energy (10.2-11.8 uJ/page) assumes clock gating while the accelerator waits for a read, and the layout does not implement it. As built, the cost is 9.7-24.6 uJ/page, which exceeds the Cortex-M4 bound (9.5-14.7 uJ) at the slower reads. The abstract says "at similar estimated energy" without this condition.
2. **Accelerator power.** The accelerator draws 76.0 mW while busy (79 % of it clock tree, flip-flop clock pins and SRAM macro; X90). That is about 7x the 10 mW of the 64 MHz Cortex-M4 it is compared with (156 pJ/cycle). Energy parity is a coincidence of the shorter runtime, not a low-power design: there are 8,966 flip-flops because the FIFO and tables are implemented as flops, and there is no gating.
3. **Baseline MCU.** The comparison MCU is a 64 MHz Cortex-M4, and its cost is a static instruction-timing bound. Current low-power Cortex-M4F/M33 parts run at 2-3x that clock, and vendors report single-digit uA/MHz. Such a part would shrink the 5-11x gap to roughly 2-4x, and could have lower energy per page than the ungated sky130 datapath.
4. **End-to-end time.** Sending the detected events takes 2.6 min per night (Table I). The time to deliver a full report therefore improves from 6.7-10.3 min to about 2.6 min, i.e. 2.6-4x, not 5-11x. The text says this in Section III; the abstract and conclusion do not.
5. **Two baselines on two platforms.** Table I uses the unoptimized RV32IM figure (465,643 cycles, 9.3 ms), although an optimized measured figure exists (303,132 cycles, 6.1 ms; X83). The reference MCU, meanwhile, is a bound that was never compiled or run.

**Revision.**

- Implement clock gating, or quote the ungated energy in the abstract and conclusion.
- Measure the Cortex-M4 kernel on hardware: cycles on any M4 board via DWT_CYCCNT, and energy with a power analyzer. Add one modern low-power MCU (a higher-clock M4F/M33 class part) as a sensitivity row.
- Report end-to-end delivery time, including the radio, in the abstract.
- Use the optimized RV32IM figure, or drop the RV32IM row.

### M5. No physical flash and no measured end-to-end node; the scan model assumes overlap that the board does not show

**What.**

- The board reads a flash emulator over DMA. The QSPI read port (X88) was verified only against a behavioural model in simulation, and the main text never mentions it.
- The pipelined scan of Table I assumes that the next page's transfer overlaps the replay passes. The single-buffer design does not do this, as the Limitations section admits. A single 4 KB buffer that must be replayed three times cannot accept the next page while being replayed, so the "flash-bound" claim needs either a second buffer (which doubles the area that dominates the silicon, 47 %) or a stall.
- The measured board one-page query (8,951 cycles) includes emulator DMA, which tells nothing about real NAND tR/tRD and the bus.

**Why it matters.** "Flash-bound", "0.9-1.4 min per night" and R5 are the paper's main system claims, and none has been shown on a system with a NAND device.

**Revision.**

- Attach a real serial NAND (W25N01GV on a Pmod, or a similar part) to the existing QSPI port on the Arty board, and measure page latency and scan throughput.
- Either implement double buffering and report its area/energy (sky130 macro x2), or recompute Table I without overlap.

### M6. The architectural generality claim (state vector, STA/LTA lane) is supported in hardware but not in accuracy

**What.** The STA/LTA lane costs 857 LUTs (17.6 %; it missed its pre-registered bound of 488). Yet lookback does not recover the STA/LTA loss: L = 2 is -0.12 (-0.34 to +0.10), and one unit falls from 0.62 to 0.15 (results/X93_stalta_generalization.md). The registered prediction for STA/LTA self-masking also failed in 0 of 12 settings, and was repaired post hoc by removing kappa.

**Why it matters.** The abstract and contributions present "STA/LTA adds one lane per slot" as evidence that the architecture generalizes. The accuracy evidence says the architecture's remedy does not yet work for STA/LTA.

**Revision.**

- State in the abstract that lookback did not restore STA/LTA recall, or find the L at which it does.
- Otherwise present the STA/LTA lane as an implemented option without an accuracy claim.

### M7. Readability and form fall short of journal standard

**What.**

- **Abstract.** It packs 15 numeric results and qualifiers ("in point estimate (equivalence not shown)", "a secondary test") into one paragraph. Its second sentence ("Answers independent of the query's shape at bounded reads depend on a bounded page window...") is opaque to a general reader.
- **Body text.** It is a sequence of hedged results with ledger IDs (X55, X62, X91, X97...), lab vocabulary ("knob", "structure", "units", "smoke test", "page-scoped") and many "exploratory/registered/post hoc" qualifiers per paragraph.
- **Structure.** The contributions list Sections IV, V, VI, then III. Section VII mixes synthetic injected-pulse "design signals" with real data.

**Why it matters.** This is a reviewer-facing ledger rather than a paper. Sensors Journal readers will not get through Sections IV-V.

**Revision.**

- Rewrite the abstract around three sentences: problem, finding (with absolute recall and precision), and system result (with conditions).
- Move test IDs and the registration bookkeeping to the supplement.
- Define each term once in a short system-model section with a figure of the node.
- Cut Proposition 3, or move it to an appendix. By its own statement it never holds for Ts <= 2048 at k = 3, which is the selected regime.

### M8. Reproducibility and verifiability

**What.** The registration is in a private repository ("cannot be verified independently"). Data availability is "will be released with the final version". For a paper whose evidentiary weight rests on pre-registration and bit-exactness, both should be verifiable at review.

**Revision.** Deposit the rules (with commit timestamps), scripts, trial lists, RTL and the reference model in an anonymized archive (Zenodo, OSF or an anonymized Git) now, and cite it.

## 4. Minor issues

1. **Abstract "38 %".** X62 gives stateful 0.337 and page-local 0.212, a loss of 0.125/0.337 = 37 %. The 38 % comes from the rounded values (0.13/0.34). Use 37 % or report the exact values (the Conclusion repeats 38 %).
2. **Intro disagreement figures (15.3 % / 71.8 %).** These come from the seven design signals (results/X6b_consistency.md: 84.7 % and 28.2 % agreement with FIR history, aggregated trial -> group -> signal; pooled 19.9 % / 80.4 %). The text does not say which data or which aggregation. State both.
3. **"16.8 or more warm-up pages on average."** I could not trace this figure to a results file. X32 gives per-structure convergence of 2 to >32 pages. Weighting by the 74 fold selections gives about 13.5 with >32 counted as 32, so the selection set behind 16.8 must be stated. A mean of a quantity censored at ">32" should not be quoted to one decimal.
4. **X95 ledger inconsistency.**
   - results/X95_slo.md reports, in its prediction check, 1.54-1.57 energy-limited rescans a day at 20 % of the budget, while its own table and the paper give 1.0-1.4 (14.8 J / 10.8-14.3 J = 1.03-1.37). The supplement's "numeric predictions met" for X95 rests on the inconsistent line; the predicted 1.3-1.7 only partly overlaps 1.0-1.4.
   - results/X80_birdvox_service.md gives a one-page query of 0.20 ms, against 0.38 ms in the paper (X95).
   - Reconcile both.
5. **X88 citation.** The supplement lists X88 (QSPI read port) as cited in "Architecture", but the main text never mentions it.
6. **X81 wording.** The registered verdict for H-B is "exogeneity suffices (time direction irrelevant)". The main text says "Exogeneity is necessary but not sufficient". No test establishes necessity, since no endogenous start with small, unaligned error was tested on real calls. Align the wording.
7. **Failed control in X55.** The registered control (page-scoped stateful within +-0.03) is listed as "missed" in the supplement but is not reported as failed in Section V. Fig. 1 then switches the reference to the page-scoped stateful detector. Say so in the text.
8. **Lookback above the reference.** Lookback L = 2 exceeds the "reference" stateful recall (+0.05 / +0.04), and the page-scoped stateful detector also exceeds it (+0.024). This suggests that R6 (agreement with the whole-log detector) is not the right accuracy objective for event recall at a byte budget. Discuss this; it also bears on M1.
9. **Fig. 1.**
   - The recall axis runs to 1.5 (recall <= 1).
   - The legend covers the data.
   - The caption mentions intervals that are not drawn.
   - The legend's "stateful, page-scoped events" is not the registered reference.
10. **Fig. 2.**
    - Notation switches between page i (caption) and j/k (text).
    - The host-to-datapath label "j, h, k, L" uses an undefined h.
    - Text in the figure is not extractable (it renders as "j ¡ L" in text extraction), so check font embedding.
11. **PACT** is used in Table II, the text and the ASIC area ("the logic includes PACT") without a citation or definition.
12. **The 45 nm per-operation estimate** [31] is called "a lower bound", but per-operation energy tables leave out control, clocking and SRAM, which are 79 % of the measured power. Drop the row or label it as not comparable.
13. **BLE goodput.** 703 kbit/s goodput assumes 2M PHY with DLE under ideal connection parameters. Give the PHY and connection interval, and a sensitivity at a realistic phone-central throughput.
14. **Event FIFO overflow.** In results/board_v3/E3_bitexact_v4.csv, 20 of 284 runs have dropped events (valid = 0; bit-exact because the reference models the drops). The paper never discusses event-FIFO overflow, which matters for low-threshold sweeps over a night. State the FIFO depth and the drop policy.
15. **Table I** has eight columns crammed into a page-width table with a five-line footnote. Split it into a cost-per-page table and a service-level table.
16. **R2 motivation.** "Hosts merge, cache and re-issue queries" is the entire motivation for R2. Give a concrete use case where the same page is analysed by overlapping queries with different extents and a mismatch would cause harm.
17. **Proposition 2.** The 1 - 1/Tb factor assumes the exact recursion. Under Q.16 truncation the contraction stops at a floor. State the floor's size, or note that decisions empirically coalesce (X32).
18. **Self-citation of a private ledger.** "Committed to a private repository" appears in both the main text and the supplement. Reviewers cannot use it; see M8.

## 5. Decision probabilities

| | Reject | Major revision | Minor revision | Accept |
|---|---|---|---|---|
| Submitted now | 55 | 37 | 7 | 1 |
| If M1-M3 were resolved | 20 | 50 | 26 | 4 |

The main reasons for rejection now are threefold: fit (no sensor-system measurement), the unjustified R3 against a warm-up baseline (M1) and the unclosed energy budget (M2). Resolving M1-M3 makes the problem statement defensible and the detection claim relevant. M4 and M5 (no real flash, the ungated energy and the M4 baseline) would still leave a major revision likely.

## 6. Single most valuable change

Add "stateful detection with a converged warm-up of W pages" as the main baseline, in both accuracy and cost, and quantify the query mix under which R3 (at most L+s-1 extra reads) actually binds. The authors' own X32 data show that a W-page warm-up already gives the whole-log decisions on 100 % of pages with a single state register, and their cost numbers suggest that W = 17-32 extra reads are negligible in latency and energy. If the slot architecture cannot be shown to beat this baseline for a realistic sensor-node query mix, the hardware contribution has no motivation. If it can, that comparison becomes the paper's central result.
