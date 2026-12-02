# Review J16 (systems / sensor-node hardware reviewer), IEEE Sensors Journal

Manuscript: "Adaptive Event Detection on Archived Flash Pages: Why Page-Level Normalization Fails, Three Exogenous Starts, and a Read-Path Datapath" (main_sensj.pdf, 10 pp.; Supplement: ledger of registered tests and Proposition 3).

Numbers were checked against results/X80, X88, X95, X98, X98c, X99b, X100, X100b, X100c, X64, X64b, X60, X57, board_v3/X96, hw/vivado/reports_v4 and hw/asic/reports.

## 1. Summary

The paper looks at a sensor node that writes raw samples (24 kHz audio, 10 h a night, 421,875 pages of 4 KB) to NAND flash. The host picks the detector configuration only at query time, so the detector runs over the archived pages. The detector is a band-pass FIR followed by a running-mean baseline/scale detector (and a recursive STA/LTA variant). The question is which state the recursion should start from on each page.

The authors argue that page-level normalization (restarting from the page's own mean and mean absolute deviation) lets a page's events raise their own threshold, a read-path version of CFAR target masking. They support this with:

- BirdVox-full-night: one night, six co-located units. In the registered matched-bytes test X98, page-local detection lost 0.191 recall (−0.248 to −0.135) against a page-scoped stateful reference.
- NBM European migration recordings: the loss replicated at −0.073.
- Mask controls, a self-censored start, and a recursive STA/LTA arm.

They compare three "exogenous" starts: a stored 17-value write-time sketch, a converged warm-up, and lookback over L pages. They then present an RV32IM SoC datapath (Artix-7, plus a sky130 post-layout estimate) that supports all of these. It has state slots with a programmable stagger, a keep bit, a reversed buffer replay and an STA/LTA lane, and is bit-exact with a reference model in RTL and on a board with a flash emulator. The system claim: a whole-night scan runs 4.8–11× faster than a static bound for an optimized Cortex-M4 at 104 MHz quad SPI, at similar energy. The authors themselves say the gain is latency, not energy, and that point queries need no accelerator.

The work is careful and unusually candid about its limits. The supplement ledger, including failed and inconclusive tests, is commendable. But the core detection finding is close to a known effect. The hardware's value rests on a narrow, unmeasured usage pattern, and nearly every system-level number is a model, a static bound, or an estimate whose stated conditions (clock gating, 104 MHz SPI, pipelined transfer, a larger NAND part) the implemented system does not meet.

## 2. Fit, significance, closest prior work

**Fit.** The topic is borderline but acceptable for IEEE Sensors J. In-storage event detection on battery recorders is sensor-system work. The manuscript, however, reads as three papers:

- an empirical detection-statistics study (Sections IV–V),
- a design guide (VI),
- an FPGA/ASIC datapath (VII).

Each is too thin to stand alone. The three-part title signals this.

**Significance.** The central mechanism is that a reference window containing the target inflates its own threshold. That is classical CA-CFAR masking (Rohling [8], Gandhi and Kassam [24]), and seismic recorders already freeze the LTA during triggers [26]. The authors acknowledge this. The remedy (start the recursion from data that precede the page, or warm it up) is also the obvious one. The paper's own results show the most obvious remedy, a converged warm-up, is "exact in practice" on the design signals and costs "a negligible share" of a whole-night scan (Section VI). What remains new:

- the read-path, query-time setting, and the R2 (query-independence) requirement;
- the empirical size of the loss on two bird data sets;
- a staggered-slot datapath that delivers lookback at q+L reads.

The practical importance of the first and third items depends on usage assumptions that are argued, not measured (see Major 3).

The baseline is also narrower than the practice it is said to represent. The cited practices normalize over 10 s spectrograms [2], 75 s segments [1] or monthly streams [4]. Here the "page" is 2,048 samples, i.e. 85 ms at 24 kHz, a flash artifact comparable to a bird call's duration. The authors' own page-length test (X56) shows the loss shrinking from −0.23 at 43 ms pages to −0.02 at 341 ms pages. Aligned 4-page block normalization loses only −0.026 (X99b, inconclusive against lookback). So the headline "page-level normalization fails" is really "normalizing over a block shorter than the normalizer's time constant and comparable to the event fails". That is expected from first principles and is not shown for the cited practice.

**Closest prior work.**

Cited:
- Computational storage: Active Flash, Summarizer, INSIDER, Biscuit.
- Sensor flash databases: MicroHash, FlashDB, TSAR, Mathur et al.
- CFAR masking and censoring.
- Glacier-style replicated window state; tail-canceling IIR.

Missing, and most relevant to this journal's readers:
- On-node acoustic detection on low-cost recorders: Hill et al., AudioMoth (Methods Ecol. Evol., 2018); Prince et al., deploying detection algorithms on AudioMoth (Methods Ecol. Evol., 2019). The 40 Belize gunshot clips used in SM3 appear to come from that line of work.
- Normalization and adaptation for BirdVox-type sensor networks: Lostanlen et al., "Robust sound event detection in bioacoustic sensor networks" (PLoS ONE, 2019), and "Per-channel energy normalization: why and how" (IEEE SPL, 2019). These are the closest prior work on normalizer time constants versus event masking on exactly this data set, and should be discussed in Section II and used to position the 85 ms block against the PCEN time constants practitioners actually use.
- Low-power always-on acoustic event-detection front ends (IC literature). These are the alternative to archiving raw audio at all, and the paper does not explain why the node must store raw audio rather than detect at acquisition with a small set of configurations.

## 3. Major issues (most severe first)

### M1. The system-level energy and latency claims are not supported by the system that was built. Several stated conditions are contradicted by the authors' own artifacts.

What:

**(a) Flash speed.** Table I and the abstract headline (4.8–11× at 104 MHz quad SPI) assume a 104 MHz SPI read of 129–199 µs per page. The QSPI read port actually implemented (X88) runs SCK = clk/2 = 25 MHz and needs 16,468 clocks per page, i.e. 329 µs at 50 MHz. That is slower than the paper's 32 MHz case (306–376 µs). On the implemented port the speed-up over the Cortex-M4 bound would be about 953–1469 µs / 329 µs ≈ 2.9–4.5×, not 4.8–11×. The port is not mentioned in the main text. The board uses a flash emulator. The pipelined overlap of the next page's transfer with the replay passes is assumed but "not shown" (Section IX).

**(b) Energy method.** "Similar energy" depends entirely on which of three per-page datapath figures is used:

| Method | Datapath energy per page | Scan energy vs. Cortex-M4 bound |
|---|---|---|
| 45 nm per-op estimate | 1.2 µJ (of which 0.94 µJ is the waiting core) | 7.0–9.8 J vs 10.5–15.5 J, i.e. lower |
| FPGA-measured increment | 3.15 µJ | not given |
| sky130 post-layout | 10.2–11.8 µJ | similar |

The sky130 figure:
- assumes clock gating that is not implemented (ungated: 9.7–24.6 µJ, worse than the M4 at slow reads);
- comes from an RTL that predates the STA/LTA lane;
- has 521 VDD–VSS shorts at the SRAM macro (hw/asic/reports/par/psm_shorts_count.txt = 521, identical in fold);
- has no IR analysis;
- uses activity from one short synthetic test;
- relies on a compiler SRAM power model that puts 18 mW in a 4 KB macro (23.6 % of 76 mW).

At 76 mW, the accelerator draws roughly 7–8× the 64 MHz Cortex-M4's ~10 mW (156 pJ/cycle × 64 MHz). It reaches parity only by finishing sooner. Comparing a 130 nm open-PDK estimate with a commercial MCU datasheet is not apples to apples.

**(c) Budget and storage.**
- The 74 J/day budget (27 kJ/yr) leaves out the acquisition front end. Simple arithmetic: any recording chain drawing 2 mW for 10 h uses 72 J, the whole daily budget. So the scenario is not physically consistent. The front-end power of a 24 kHz recorder (microphone, ADC, MCU managing DMA and flash writes) must be stated and included; otherwise "about one rescan a day" and "20 % of the budget for queries" are artifacts of an arbitrary number. With a realistic front end the absolute budget is larger, scan energy becomes a smaller share, and the time limit (81–125 vs 600–926 rescans) could become the binding constraint. That would change the paper's own conclusion ("energy is not the gain").
- The priced NAND (W25N01GV, 1 Gbit = 128 MB) holds 1/13.5 of one night (1.73 GB). The paper "assume[s] a larger part with the same per-page cost". This is a material assumption: per-page read and program energy and timing of multi-Gbit SPI NAND, or the SD cards that real recorders use, differ. SD cards also put an FTL controller between the array and any "read-path" logic.

**(d) MCU baseline.** The MCU baseline is a static instruction-timing bound for a 64 MHz Cortex-M4, not a measurement. The compiled C the authors did count is 156–199 k cycles, 1.7–3.3× the bound. The node in Table I already contains an nRF52840 (its BLE and per-cycle energy are used), so measuring the optimized kernel on it is cheap and should be done. The RV32IM row combines the authors' SoC cycle count with the nRF52840's per-cycle energy, mixing two devices.

Why it matters: For a Sensors J readership the hardware contribution must be judged on demonstrated system behaviour. At present the headline speed-up uses a flash rate the SoC cannot drive. The energy parity uses an unimplemented clock gate on a layout with PDN shorts. The budget cannot power the recorder it describes.

Revision:
1. Measure the optimized Cortex-M4 kernel on the nRF52840 (cycles and current).
2. Report the scan at the implemented 25 MHz SCK, or implement a faster port and show it on real SPI NAND.
3. Add the double-buffered transfer, or report non-pipelined scan times.
4. Implement clock gating, or drop the gated sky130 row from the headline.
5. Fix the PDN shorts.
6. Put the front end into the budget, with a cited power figure for a 24 kHz recorder.
7. Price a NAND part (or SD card) that holds a night.

### M2. The evidence base for the detection claim is narrow, its main metric does not measure the stated objective, and abstract-level claims draw on post-hoc re-analyses.

What:

**(a) Sample size and independence.** The primary result rests on one night of six co-located units (n = 6, t intervals with 5 df; the minimum sign-flip p of 0.031 is reached in every positive test). Units at one site on one night are not independent replicates of deployment conditions. The authors say so in Section IX, but the abstract and conclusion generalize ("page-level normalization fails").

**(b) Weak detector.** At 10× the true-event bytes, the reference finds 0.391 of calls at precision 0.06, and page-local detection 0.200 at precision 0.03. The paper should state what a 0.19 absolute recall loss means for a practitioner using this as a pre-filter, and whether it persists for a stronger front end (e.g., a band-energy or PCEN-spectrogram detector) on the same read path.

**(c) Metric versus objective.** R6 defines accuracy as decision equality with the stateful detector. Every result is instead recall at matched bytes, and lookback with L = 2 exceeds the reference by 0.023–0.040 at several slow structures (X100c), which the authors attribute to "an inflated start scale [that] can help". So "recall minus reference" is not a distance to R6. Decision agreement should be reported directly: the fraction of pages, or of event samples, identical to the stateful run. The agreement data exist (E11, X78 counted 388,800 pages).

**(d) Abstract claims from report-only re-analyses.**
- "At every fixed structure with Ts ≥ 2,048 ... lookback recalled at least as much as the sketch on the flight calls, and on the independent recordings their order depended on the structure" rests on X100c, which is labelled "report only" and re-analyses seen curves. Its rule has no commit hash in the ledger.
- X100b's registered criterion was "met at Tb = 32 only".
- X98c, used for "holds at budgets of 3 to 20× and with the threshold transferred", is likewise a re-analysis of seen curves.

These belong in the body as exploratory, not in the abstract.

**(e) Analysis choices made after seeing data.**
- The 10× budget was fixed after an exploratory re-analysis of the inconclusive 2× test.
- The reference changed between analyses: the X55 control "failed" (+0.024), and the page-scoped reference was adopted for X98.
- The primary X98 metric reads recall on each held-out unit's own envelope (a per-unit oracle threshold).

The fresh draws protect against segment overfitting only, as the authors note.

**(f) Mixed independent-data evidence.**

| Test | Outcome |
|---|---|
| X75 | not judged (7 of 16 units feasible) |
| X72 | inconclusive |
| X57 (Baltic) | not testable |
| X67 (right whale) | not evaluable |
| NBM (X100) | replicated at −0.073 |

On NBM the folds are random file folds, not recorders, the labels are species labels "possibly incomplete", and every detector selected Ts = 512, a different regime from BirdVox (Ts = 8,192).

**(g) Registration.** "Registered" means committed to a private repository, often hours before the run (X98 at 11:0x, X99 at 11:3x and X100 at 12:3x, all on 12-02). It cannot be verified. "Pre-specified" is the accurate word, unless the repository and hashes are released to reviewers now. "Will be released with the final version" is not sufficient for a claim built on registration.

Revision:
1. Add at least one more night or site of BirdVox-type data with recorder-level independence, or reframe the claim as specific to this data set.
2. Report decision agreement with the stateful run as the R6 metric, next to recall at matched bytes.
3. Move X98c, X100b and X100c statements out of the abstract, or label them exploratory there.
4. Provide reviewers with an anonymized copy of the rule repository.
5. Discuss the precision regime and test one stronger front end.

### M3. The workload that justifies the accelerator (repeated full-night rescans within a host session) is asserted, not measured, and partly unnecessary.

What:
- The paper concludes that the datapath's only gain is latency of a re-configured whole-night rescan within a host session, and that point queries need no accelerator.
- Session lengths are not measured; 1, 5, 15 and 30 min are "sensitivities".
- The listed reasons for rescans include "a threshold sweep". For a fixed structure the decision y − b > kCs is monotone in k. A single scan at the lowest k of interest that reports each event's peak margin (y − b)/(Cs) lets the host sweep k without rescanning. Only filter or time-constant changes need a rescan.
- After acceleration, sending the detected events takes 2.6 min, longer than the 0.9–1.4 min accelerated scan. End to end, a full-night report takes about 2.6 min with the datapath versus 6.7–10.3 min with the M4 bound, a 2.6–4× gain, not 4.8–11×.
- The converged warm-up's cost argument (Section VI) also undermines the case for the staggered slots: a bounded read count "matters only when reads are expensive or many short queries arrive", and that query mix "is argued, not measured" (Section IX).

Why: Without a demonstrated need for repeated filter or time-constant rescans in a time-bounded session, a 5.5 k-LUT, 38-DSP accelerator (about 30 % of the SoC's 18.6 k LUTs in reports_v4) is a solution looking for a problem. A Sensors J reader will ask whether a faster MCU (higher clock, M33/M7-class DSP extensions) closes the remaining 2.5–11× gap at lower integration cost. The compute-bound premise (R5) depends on choosing a 64 MHz M4.

Revision:
1. Give a concrete query trace or user study (even a small one from the BirdVox or NBM user community), or a cited monitoring protocol, that requires k-independent rescans within a session.
2. Report end-to-end report latency including the radio.
3. Add the margin-reporting alternative for threshold sweeps.
4. Compare against at least one faster commodity MCU's datasheet or measured throughput.

### M4. The mechanism is not established, and the measured call extent conflicts with typical flight-call durations.

What: The mask controls, the "finite-strength regime" argument, and the statement that "a single flight call fills about 0.06 of a page" use energy-defined extents. Per X60 the median extent is 5 ms (IQR 2–18 ms), from an envelope above max(peak − 20 dB, floor + 3 dB). For comparison, the authors' own Baltic flight-call labels (X57) have a median duration of 0.129 s (90 % quantile 0.224 s), i.e. about 1.5 pages. If calls typically span a page or more:
- the call mask (5 ms plus 10 ms on each side) masks only part of each call;
- the "random mask" control is not matched to what actually contaminates the start;
- flight calls may lie in or near the ρ regime of Proposition 3, contrary to the paper's claim.

The authors also report that a median start, "which a few contaminated samples should hardly move, fails as much" as the mean, and they "have no explanation". That points to something other than (or in addition to) events in the statistics, for example within-page non-stationarity of the 2–9 kHz band at 85 ms scale. The fixed-setting test of a selective threshold shift failed its rule (SM6), and the conditional-miss test outside BirdVox (X82) was inconclusive once run as registered.

Why: The paper's title promises "why" page-level normalization fails. The evidence supports "that" it loses recall on these data, and that removing energy-defined call cores from the statistics recovers most of the loss relative to a random mask. It does not establish the cause.

Revision:
1. Reconcile the 5 ms extents with annotated durations (BirdVox-full-night has point annotations; use a duration-labelled subset or the Baltic labels).
2. Redo the mask control with duration-based masks.
3. Explain the median-start result, or drop "why" from the title.
4. Report the start-state error (scale inflation at the call) as a function of call share of the page, with the actual distribution.

### M5. Presentation is not suitable for a journal readership in its current form.

What:
- The text reads like a lab notebook: more than 20 experiment IDs in the main text (X55, X62, X66, X81, X82, X91, X93, X97, X98, X98c, X99, X99b, X100, X100b, X100c, ...), nested caveats in almost every sentence, and an abstract dense with intervals.
- Table II mixes four metrics and two references across columns. The reader must decode "registered / held-out interpolated / matched bytes" and "first / second sample" conventions.
- Fig. 2 is a five-box diagram. For a paper with a hardware contribution it lacks the microarchitecture: FIR, update unit, slot register file, pass sequencing, stagger timing, and where the four pipeline stages sit.
- There is no timing diagram of the three passes per page against the flash transfer.
- Section VIII ("Results across signals") is a loose collection of exploratory results, some contradicting the predictions.

Revision:
1. Pick one primary story for this journal: the system (node, flash, datapath, measured scan) with the detection loss as motivation, or the detection study with the hardware as a short feasibility section. Not both at equal weight.
2. Move test IDs and the inconclusive or exploratory arms to the supplement.
3. Restructure Table II into a primary (X98) table plus a supplementary table.
4. Add a real datapath block diagram and a pass/transfer timing diagram.

## 4. Minor issues

1. Section VI: "at Ts = 512 every start that excludes the page's events lies within 0.015 of the reference (X100b, X100c)". In X100c, BirdVox fresh, Tb = 512 / Ts = 512, previous-page statistics lie at +0.016. Restate as "within 0.016" or restrict to Tb = 32.
2. Table III and Section VI: lookback is said to cost "12.5 µJ (L = 1) or 25.1 µJ (L = 2) per one-page query". The Table III totals differ by only 12.5 µJ (248.9 vs 236.4 µJ), because the totals include radio energy for different event counts at a fixed knob (X64). State this, or the totals look inconsistent with the per-read cost.
3. The break-even "0.19 one-page queries per written page" equals 4.05 / (25.08 − 3.98) per X64b, i.e. it subtracts a 3.98 µJ sketch read per query that the text never mentions. Give the formula.
4. sky130 area: 0.772 mm² logic + 0.722 mm² macro = 1.494 mm², but the router's design area is 1.542 mm² (final_report.txt), and "47 % of the placed area" matches 0.722/1.542. Define what "logic area" and "placed area" include.
5. "79 % activity-independent (clock tree, flip-flop clock pins, SRAM macro)": the Sequential group (29.5 %) includes data-dependent internal and switching power (1.92 mW switching), so labelling it all as clock-pin power is loose. Clock-tree power is frequency-dependent, not activity-independent in the usual sense. Rephrase as "not data-dependent".
6. "Q.16" is undefined (Q16.16? 16 fraction bits in what word width?). State the word widths of b, s and a.
7. The internal results disagree on one-page query latency: X80 gives 0.20 ms (L = 0) and 0.60 ms (L = 2), X95 and the paper give 0.38 and 0.93 ms. Make the released data package consistent.
8. X62: the 95 % t interval excludes zero (−0.249 to −0.001), but the exact sign-flip p = 0.0625. Say which criterion the registration used.
9. X100 lists its rule as "ed9f5a0 (+c067acd)". Explain what the amending commit changed and whether it came before the run.
10. The converged warm-up is recommended in the design guide, but at the flight-call optimum (Ts = 8,192) it did not coalesce within 32 pages even on the design signals, and was never a separate arm on flight calls. The Table III energy (649.3 µJ) is a design-signal geometric mean. Qualify the design guide accordingly.
11. "Observation 1" and "Proposition 2" are elementary (finite window versus IIR; exponential forgetting with a Lipschitz coupling). Proposition 3 is only in the Supplement, yet the main text cites its threshold (ρ ≈ 0.51 at Ts = 8,192). Either shorten the analysis to a remark or bring Proposition 3 into the paper.
12. The BirdVox units are single-board computers whose power supply is unspecified. The data are not from the energy-constrained node of Section III. Say so in Section III, not only in Section V.
13. Fig. 1: give the number of trials per point and say whether the NBM "six" are folds (they are). The caption says "over six" for both panels.
14. Fig. 2 uses page index i while the text uses j for the same role. Unify.
15. "Exogenous/endogenous start" is non-standard terminology for this readership. Define it once in plain terms ("a start that excludes / includes the page's own samples").
16. "Page-scoped events" (events truncated at page ends) is used from the abstract on, but defined only in Section V.
17. The Table I footnote is a paragraph. Move its assumptions (budget, write energy, NAND capacity, gating) into Section III text.
18. Seismic (Section VIII): a 256-sample LTA fits inside a page, so the result that L = 1 "restores by construction" is trivial. Either drop it or use an operational LTA length (tens of seconds).
19. Data availability: release the code, RTL and rule repository to reviewers now (anonymized link), especially since the registration claim depends on it.
20. Board energy "1–3 % more" (3.18 vs 3.15 µJ) is about 1 %. Give the measurement uncertainty of the FPGA power method (XADC?) so that a 0.03 µJ difference is interpretable.

## 5. Decision probabilities

As submitted:

| Reject | Major revision | Minor revision | Accept |
|---|---|---|---|
| 50 | 40 | 8 | 2 |

If M1, M2 and M3 were resolved:

| Reject | Major revision | Minor revision | Accept |
|---|---|---|---|
| 20 | 50 | 26 | 4 |

Resolving M1–M3 would mean: measured MCU baseline, a scan at the implemented flash rate (or a real fast port) with front-end-inclusive budget and adequate NAND; a second independent night or site plus decision agreement as the R6 metric, with re-analyses out of the abstract; and a measured or cited workload needing rescans. Even then, the novelty concern (CFAR masking plus an obvious warm-up remedy) and the presentation (M5) would likely keep at least one reviewer at major revision.

## 6. Single most valuable change

Make the system claim true of the system that exists. Measure the optimized detector on the node's own nRF52840. Run the datapath scan on real SPI NAND at the flash rate the implemented port can drive (or implement the faster port), with double buffering. Report end-to-end report latency, including the radio, against an energy budget that includes the 24 kHz acquisition front end. If the datapath still wins clearly under those conditions, the paper has a Sensors J contribution. If it does not, the paper should be recast as a detection-methodology study, with the hardware reduced to a short feasibility note.
