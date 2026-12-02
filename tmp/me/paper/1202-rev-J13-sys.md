# Review J13 (system / hardware reviewer), IEEE Sensors Journal

Manuscript: "Adaptive Event Detection on Archived Flash Pages: Why Page-Level Normalization Fails, Three Exogenous Starts, and a Read-Path Datapath" (main_sensj.pdf, 10 pp.; supplement 3 pp.)
Reviewer profile: sensor systems, low-power nodes, embedded sensing hardware, event detection.
Checked against: results/X32, X55, X62, X64, X64b, X80, X91, X93, X94, X95, X97, X98, X99, board_v3/X96*, hw/vivado/reports_v4/, hw/asic/reports/{par,fold}/, host/isp/defs.py.

---

## 1. Summary

The paper considers a recorder that archives raw samples (24 kHz audio, 421,875 pages of 4 KB per night) in NAND flash. A host picks the detector configuration only at query time (R1), wants a page's answer to be the same in every query that contains it (R2), and pays for every extra page read (R3). The detector is a running-mean adaptive threshold (baseline b, scale s, first-order recursions with power-of-two time constants) behind a 16-tap FIR filter, plus a recursive STA/LTA variant. The question is how to start the recursion on a page. The paper's answers are:

1. Starting from the page's own statistics ("page-local", endogenous) loses recall on BirdVox flight calls: −0.191 (−0.248 to −0.135) at matched output bytes in a registered test on fresh segments (X98). Earlier registered tests (X55, X62), a chance baseline (X91), mask controls (X66, X81), a self-censored start (X97), recursive STA/LTA (X93) and an extended grid with a 96-page warm-up reference (X99, −0.132) agree.
2. Three starts that do not contain the page's events are compared: a stored 17-value write-time sketch, a converged warm-up, and bounded lookback over L pages. At matched bytes, L = 2 recalled 0.045 more than the sketch.
3. A read-path datapath (3 state slots with programmable stagger, keep bit, 4 KB page buffer with reversed replay, STA/LTA lane) is bit-exact with a reference model in RTL and on an Artix-7 board with a flash emulator. sky130 post-layout estimates are given.
4. A system analysis against a static bound for an optimized Cortex-M4: whole-night scan 5–11x faster at 104 MHz quad SPI, at similar estimated energy only if the accelerator clock is gated (not implemented). Energy limits every design to about one rescan a day.

The authors are unusually candid about limitations, and the supplement's test ledger is commendable. The submission still has three problems. (i) The system scenario and its energy accounting are not grounded in a real node. (ii) The hardware claims rest on models, an emulator and an unmeasured baseline. (iii) The accuracy evidence comes from one night of six co-located units, using a weak detector. On top of these, the recommended lookback configuration in X99 uses a time constant the datapath cannot run.

---

## 2. Fit, significance, closest prior work

**Fit.** Partial. The topic (detection on archived sensor data on a battery node) is in scope. But the paper has no sensor hardware, no measured node, a hypothetical recorder (the BirdVox units are single-board computers with an unspecified supply, as the paper notes), a flash emulator instead of flash, and a datasheet energy model. Its centre of gravity is an algorithm and storage-system study with a digital accelerator attached. A Sensors J reader will look for the measured node-level evidence (a real MCU, real NAND, real power) and will not find it.

**Significance.** Moderate for the algorithmic finding, low for the hardware as it stands.

- The phenomenon is well known in neighbouring fields: block statistics that contain the target raise the target's own threshold. This is CFAR target masking [4], [20], and initial-state transients of IIR filters on blocks are a classical topic. That a warm-up (or lookback) removes it is expected. The paper's own Proposition 2 is a standard contraction bound. The new contribution is quantifying it at query time on a page-granular read path. That is useful, but narrow, and shown on one data set.
- The paper's own numbers show the hardware benefit is latency for an operation that energy allows about once a day. The scan takes 0.9–1.4 min instead of 6.7–10.3 min. Power-proportional always-on acoustic detectors are typically in the microwatt range. By contrast, the accelerator draws 76 mW while busy in sky130: 79 % of that is clock tree, flip-flop clock pins and the SRAM macro, there is no clock gating, and the area is about 1.5 mm². That is several times the whole active power of the nRF52840-class MCU used as the baseline (156 pJ/cycle at 64 MHz, about 10 mW). This is not yet a low-power sensor-node design.

**Closest prior work.** Cited: TSAR / storage-centric sensor networks [1], [2]; MicroHash, FlashDB, Antelope [5]–[7]; near-storage filtering [11]–[16]; CFAR [4], [20], [21]; STA/LTA [22]; PCEN [23]; Glacier [26]; tail-canceling IIR [27].

Missing, and directly relevant:

- **On-device detection on low-cost recorders**, the natural alternative to R1 (detect at write time): Hill et al., "AudioMoth: Evaluation of a smart open acoustic device for monitoring biodiversity and the environment," *Methods Ecol. Evol.*, 2018; Prince et al., "Deploying acoustic detection algorithms on low-cost, open-source acoustic sensors for environmental monitoring," *Sensors*, 2019.
- **PCEN on BirdVox specifically:** Lostanlen et al., "Per-channel energy normalization: Why and how," *IEEE Signal Process. Lett.*, 2019, and Lostanlen et al., "Robust sound event detection in bioacoustic sensor networks," *PLoS ONE*, 2019 (BirdVoxDetect). PCEN's smoother is the same kind of first-order recursion with a start-up problem on blocks. These papers analyse PCEN on the same data set, so the paper's start-state question applies directly to the front-end practitioners actually use.
- **Archival / feedback-driven sensor storage:** PRESTO (Li, Ganesan, Shenoy, NSDI 2006) and Capsule (Mathur et al., SenSys 2006).
- **Initial states of block / forward-backward IIR filtering:** Gustafsson, "Determining the initial states in forward-backward filtering," *IEEE Trans. Signal Process.*, 1996. This bears on the backward-pass start.

---

## 3. Major issues (most severe first)

### M1. The system scenario and its energy budget are not grounded, so the hardware motivation is weak

*What.*
- The node has 74 J/day (27 kJ over a year). The shares in Table I "leave out recording, sensing and sleep"; writing the pages alone is 20.3 J/day (27 %).
- The node records 24 kHz audio for 10 h every night. A microphone, ADC and an MCU servicing DMA for 10 h draw at least milliwatts in practice. At 1 mW that is 36 J per night, and at 3–5 mW it is 108–180 J, which exceeds the whole daily budget before any query.
- The paper's own analysis then concludes that energy allows about one full rescan a day for every design (Table I, X95: 1.0–1.4 rescans at 20 % of the budget for both the sky130 datapath and the Cortex-M4 bound). Yet the R1 motivation is re-configured queries ("a threshold sweep, another species' filter, other time constants").

*Why it matters.*
- The workload that motivates query-time configuration (many re-configured rescans) is infeasible on the paper's own budget.
- The one benefit left for the accelerator is a shorter session for that single rescan (1–5 min vs 15 min). Session lengths are, by the authors' admission, unmeasured sensitivities ("1, 5, 15 and 30 min are sensitivities").
- Without the recording term, the budget arithmetic is arbitrary. A realistic budget would rescale every share in Table I and change the "one rescan a day" conclusion in either direction.

*Revision.*
1. Base the budget on a real recorder: cite measured recording power for a 24 kHz MEMS-microphone node (e.g., an AudioMoth-class device) and the matching battery, and include recording and sleep in the shares.
2. State the realistic query mix (how many re-configured rescans per day a user would issue) and show that the design serves it.
3. Compare against the write-time alternative already in the literature: on-device detection at a few fixed configurations, plus event snippets kept for re-thresholding on the host.

### M2. Hardware and system claims rest on an emulator, a static bound and unimplemented features

*What.*
- **(a) Unmeasured baseline.** The Cortex-M4 baseline is a static bound from instruction timings ("not measured"). Compiled C would need 2.4–3.1 ms per page, 2–3x the bound.
- **(b) No real flash.** The board reads a flash emulator (FLASH_PAGES = 64 in host/isp/defs.py). The QSPI read port (X88) was verified only in simulation against a behavioural flash model.
- **(c) Pipelining not shown.** The 5–11x scan speed-up assumes the next page's flash transfer overlaps passes 2–3 over the buffer. The single 4 KB buffer cannot do this, and the paper says so ("our single-buffer board does not show"). Rough estimate without overlap: about 129–199 µs flash read plus two replay passes (about 80–100 µs), so about 210–300 µs per page. That gives about 1.5–2.1 min per night at 104 MHz, i.e., about 3–7x over the M4 bound, not 5–11x.
- **(d) Energy rests on clock gating that does not exist.** The "similar energy" comparison uses the sky130 row, which assumes the clock is gated while waiting; it is not. Ungated, 9.7–24.6 µJ per page, worse than the M4 bound at slow reads.
- **(e) Post-layout limits.** Power is from a short synthetic activity trace. The power grid around the SRAM macro has VDD–VSS shorts (confirmed in hw/asic/reports/par/psm_shorts_count.txt). IR drop is not analysed. The logic includes legacy blocks (robust page detector, coefficient tables as flip-flops), so per-slot cost is not isolated. Gate-level activity power (76.0 mW) exceeded the default-activity estimate (61.6 mW), so X90 P1 was not met.

*Why it matters.* For Sensors J, the central system claim (scan speed-up at comparable energy) has to be demonstrated, not modelled. Every term in it is either a model, a bound, or depends on an unimplemented feature. Reviewers in this community can measure a Cortex-M4 on an nRF52840 board with a real QSPI NAND part in a day or two. Without that measurement, the "5–11x" headline is not credible.

*Revision.*
1. Measure the firmware detector (page-local and L = 2) on a real Cortex-M4 with a real serial NAND: time and current per page.
2. Either implement double buffering (a second RAMB36 / SRAM macro) and show overlapped scan time on the board with a real or cycle-accurate QSPI flash, or report the non-overlapped scan time as the headline.
3. Implement clock gating (or at least an idle clock-enable on the slot registers and the SRAM) and re-run the post-layout power.
4. Isolate the slot / STA/LTA cost by removing the legacy blocks from the layout.
5. Move the 45 nm Horowitz row out of Table I. It is a lower bound for a different process and invites a misleading comparison.

### M3. The X99 lookback result uses a time constant outside the datapath, and the "lookback converges" reading does not hold for it

*What.*
- In X99 (results/X99_extended.md), the structures chosen under metric (a) for lookback L = 1 (G1) and L = 2 (G2) are Ts = 65,536 in all 12 selections. L = 4 and 8 chose Ts = 8,192.
- The datapath's largest time-constant shift is RM_SHIFT_MAX = 15 (host/isp/defs.py), i.e., Ts ≤ 32,768. So the L = 2 recall 0.416 in X99 belongs to a configuration the hardware cannot execute. The same holds for T3 ("4-page block normalization stayed below two pages of lookback", −0.054) and for the L-sweep statement ("lookback approaches the reference as L grows").
- At Ts = 65,536 and L = 2, Proposition 2's contraction factor is (1 − 1/65,536)^4096 ≈ 0.94. Lookback is then essentially a nearly frozen start from page j − 2's statistics, not an approximation of the converged state. The paper presents lookback's good recall as convergence to the reference, but for the configuration actually selected it is something else.
- The L sweep is not monotone (−0.029, +0.028, −0.007, +0.003). L = 2 exceeds the reference in both X98 (+0.026) and X99 (+0.028), which a truncated approximation of the reference should not do systematically.
- The lookback-vs-sketch verdict (X98 Q2, +0.045) is driven largely by this excess: the sketch is −0.020 from the reference, lookback +0.026.
- The structures chosen in X98 are not reported.
- T3's sign-flip p = 0.062 is omitted from the main text, although the other p-values are given.

*Why it matters.*
- The abstract and conclusion say "a read-path datapath supports all three starts" and that L = 2 "recalled more than ... 4-page block normalization, and lookback approached the reference as L grew." For X99, the first statement is false for the selected L = 1/2 configurations, and the second is not explained by the paper's own mechanism.
- The design guide's preference for L = 2 over the sketch rests on a +0.045 difference whose source is unclear.

*Revision.*
1. Restrict every grid to hardware-realizable time constants (Ts ≤ 32,768) and re-run X99's L-sweep and T3 under that constraint.
2. Report the chosen structures for every arm of X98 and X99.
3. Explain why L = 2 exceeds the reference (selection on a different structure? event scoping?), and test lookback against the reference at a common structure.
4. Report p for T3.

### M4. Accuracy evidence: one night, six co-located units, a weak detector near chance

*What.*
- All confirmatory flight-call evidence comes from one BirdVox night: six co-located units with the same hardware and site. The "fresh segments" protect against segment overfitting, not against site, night or recorder.
- Calls per unit are small: X55 has 22–67 scored calls per unit and 252 in total. X99 has 35–155 per unit.
- Inference uses six-unit t intervals (5 df), with a minimum attainable sign-flip p of 0.031. X62's interval reaches −0.001, with p = 0.0625.
- Independent data do not carry the claim. X75 was "not judged" (7 of 16 units feasible). Other tests were not evaluable, not testable or inconclusive (X57, X67, X72). The pooled post-hoc result over 20 units (−0.054) is a quarter of the flight-call loss and is labelled exploratory.
- The detector is weak: recall 0.39 and precision 0.06 for the reference.
- Per X91, page-local recall reaches only the chance 95 % quantile in 4 of 6 units: unit 01 0.147 vs 0.206; unit 02 0.300 vs 0.300; unit 05 0.273 vs 0.364; unit 10 0.134 vs 0.134. The main text's "page-local detection barely [above chance]" is the pooled statement only.
- The operating point is a per-unit oracle threshold on the held-out unit's own envelope ("bytes match, the threshold is not transferred"). The deployable transferred-threshold number appears only for X99 (−0.185).

*Why it matters.*
- The title states a general result ("Why Page-Level Normalization Fails"). The evidence supports "fails for one amplitude detector on flight calls from one night."
- Practitioners on these data use PCEN front-ends plus classifiers. Whether the start-state effect matters for them is the practically relevant question, and it is not tested.

*Revision.*
1. Add at least one independent natural data set where the detector is feasible: a different site and night of flight calls, or another taxon with a reachable budget.
2. Alternatively, evaluate a PCEN front-end with the same three starts on BirdVox. PCEN is itself a first-order recursion, so the paper's question carries over directly.
3. Report calls per unit in the main text, make the transferred-threshold metric primary or co-primary, and add a segment- or call-level resampling (e.g., hierarchical bootstrap) alongside the six-unit t intervals.
4. Narrow the title and abstract to the evidence.

### M5. Undefined metrics and reproducibility

*What.*
- The main text never defines "output bytes" or "true-event bytes": event records (8 B per event per defs.py) or audio around events? Also missing:
  - the event-to-annotation matching rule (the results files use ±1,200-sample matching and 1,200-sample merging);
  - the "upper recall-bytes envelope";
  - "structure" vs "knob".
- Table II mixes three different references across its flight-call columns (events across pages; page-scoped; page-scoped with 16 warm-up pages). It also labels "Page j − 1's statistics" as an oracle without explaining why.
- Code, trial lists and seeds "will be released with the final version". The registrations sit in a private repository and "cannot be verified independently".

*Why it matters.* The headline number (−0.191 at "matched bytes") cannot be interpreted or reproduced from the paper alone.

*Revision.*
1. Add a short "Metrics" paragraph: byte definition, matching tolerance, merging, envelope, budget.
2. Use one reference throughout Table II, or split the table.
3. Deposit code, trial lists and the timestamped rule files in a public archive with a DOI now, for review.

### M6. Novelty and presentation

*What.*
- Three contributions in one 10-page paper, written as a lab notebook:
  - test IDs (X55, X62, X66, X81, X82, X91, X93, X97, X98, X99) throughout the main text;
  - many nested hedges;
  - a 220-word abstract with nine numbers;
  - an analysis section whose two "propositions" are textbook-level, and which by the authors' account do not apply to the data regime: Proposition 3 needs ρ ≳ 0.51 at Ts = 8,192, while a call fills about 0.06 of a page.
- The architectural idea (replicated slots with stagger) is positioned by the authors themselves as interpolating between Glacier [26] and tail-canceling IIR [27].
- Fig. 2 shows only boxes. There is no microarchitecture of the slot update unit, FIR, accumulators or comparator, and no flash interface.

*Why it matters.* A Sensors J reader cannot extract the design rule or the hardware design from the current text.

*Revision.*
1. Choose one primary contribution: (a) the start-state problem with its design guide, or (b) the node with measured hardware.
2. Move the propositions, the ledger narrative and most controls to the supplement.
3. Give a real datapath block diagram with bit widths and pipeline stages.

---

## 4. Number consistency (checked against the repository)

Consistent:

| Item | Paper | Source |
|---|---|---|
| X98 page-local / reference / difference | 0.200 / 0.391 / −0.191 (−0.248 to −0.135), p = 0.031 | X98_matched_bytes.md: same |
| X98 sketch, L = 1, L = 2, previous page, across pages | −0.020, −0.017, +0.026, −0.015, −0.024 | same |
| X98 L = 2 minus sketch | +0.045 (0.012 to 0.078) | Q2 −0.045 (−0.078 to −0.012) |
| X99 page-local (a) / (b) | −0.132 (−0.181 to −0.084) / −0.185 | same |
| X99 B4, T3, fixed threshold, L sweep | −0.026; −0.054 (−0.101 to −0.006); −0.242; −0.029/+0.028/−0.007/+0.003 | same (T3 p = 0.062 not reported) |
| X55 | 0.41 / 0.22, −0.19 (−0.28 to −0.09); L = 1 +0.01; L = 2 +0.05 (−0.02 to +0.11); backward −0.21 | X55_birdvox_confirm.md: same |
| X97 | −0.187; censor at 3 −0.137; 7,601 / 65 of 68,040 | same |
| X91 | 0.30, 0.08; +0.21 (0.14 to 0.29) | +0.295, +0.083, +0.213 (+0.138 to +0.287) |
| X93 | 0.52 / 0.17 (−0.35); L = 2 0.40 (−0.12) | same |
| X62 | −0.13 (−0.25 to −0.001), p = 0.06 | supplement −0.125, p = 0.0625 |
| Table I scan times, energies, rescans | as printed | X80, X95: same |
| v4 FPGA | 5,528 LUT, 3,832 FF, 38 DSP, 1 RAMB36, WNS 1.254 ns | reports_v4 utilization_hier.rpt / timing_summary.rpt: same |
| sky130 | logic 0.772 mm², macro 0.722 mm² (47 %), slack 6.2 / 3.7 ns, 76.0 / 68.0 mW | final_report.txt (std-cell sum excl. tap/fill = 0.772; design area 1.542 mm²), power_vcd.txt: same |
| X96 board STA/LTA | 74/74 trials, 4,678/4,678 pages, 13,216 events (L = 2) | X96_board_stalta_L2.md: same |
| X32 warm-up W | 4 / 16 / >32 at Ts = 512 / 2,048 / 8,192 | X32_warmup.md: same |

Inconsistencies or omissions:

1. **Table III, lookback cost.** The text gives 25.1 µJ extra per one-page query for L = 2, but 248.9 − 236.4 = 12.5 µJ. For L = 1, X64 gives 237.2 µJ (+0.8 µJ, not +12.5). The differences come from different output bytes per detector in the node model (geometric mean over design signals), which is not explained. Readers will read the table as contradicting the text.
2. **Table I note, ungated energy.** "Ungated 9.7–24.6 µJ per page" has a lower end below the gated 10.2–11.8 µJ "with the waiting core". Ungated cannot cost less than gated. X80 suggests the 0.94 µJ core is excluded from the ungated figure. State it consistently.
3. **X99 Ts out of range.** The L = 1/2 structures use Ts = 65,536 > 2^RM_SHIFT_MAX = 32,768 (M3).
4. **Count of tests.** "Page-local detection lost recall in each of the three registered flight-call tests" (Sec. VI), but four are reported (X55, X62, X98, X99). The conclusion's "in every registered test" skips X52 (inconclusive at 2x) and glosses X62 (p = 0.0625).
5. **"Exact" warm-up.** The abstract and Sec. VI call the converged warm-up "exact once enough pages are read" and say its reads "cost little". But exactness was observed on design signals only. At Ts = 8,192, the structure every unit selects on flight calls in X99, X32 shows no convergence within 32 pages. X98's reference (16 warm-up pages) is therefore itself not converged, which the Limitations admit but the abstract does not.
6. **Board verification coverage.** 41 of the 74 board trials are ECG and carry 12,477 of the 13,216 STA/LTA events (94 %). Seismic+inj and Vib+inj produce 0 events, so their bit-exactness is weak evidence. BirdVox pages were not run on the board.

---

## 5. Minor issues

1. The intro's figures "15.3 % of pages" and "71.8 %" (page-local and windowed STA/LTA disagreement) have no source section, table or test ID.
2. Fig. 1: the recall axis runs to about 1.6, so the data occupy the bottom third. The legend overlaps the first panel. The key figure is exploratory; X98 should have a figure.
3. Table II footnote symbol "s" (smoke test) is easy to misread as a unit or a stagger s.
4. Table I mixes per-page time/energy, per-scan figures and rescans in one dense table. Split it into per-page and per-scan tables.
5. The BLE goodput of 703 kbit/s at 21.4 nJ/bit is optimistic for phone hosts. Give a sensitivity range.
6. The flash needed for one night (1.73 GB) exceeds the priced 1 Gbit part. Multi-night retention, erase and wear, and the energy of keeping several nights are not discussed.
7. "Registered" tests committed to a private repository within about 48 h of each other read more like a lab notebook than preregistration. Either deposit them publicly or call them "rules fixed before running".
8. Proposition 3's "proven" condition applies only at ρ ≳ 0.51. State in the Analysis section, not only in Checks, that it is irrelevant to flight calls (ρ ≈ 0.06).
9. Sec. VII: "folding ... raises the energy by 46 %". State that this is energy per page at fixed power and longer time.
10. The paper uses "page-scoped events" versus "events across pages" without a figure. A small timing sketch would help.
11. The "robust page detector (an earlier page-local design of ours)" is never defined, yet it occupies layout area.
12. The 0.94 µJ "waiting core" energy needs its basis (which core, what clock, what power).
13. The supplement's ledger rows cite "Sec. VII" and "Natural events" section names that do not match the current main-text sectioning.

---

## 6. Decision probabilities

Now:

| Reject | Major revision | Minor revision | Accept |
|---|---|---|---|
| 45 | 42 | 11 | 2 |

If M1–M3 were resolved (grounded budget, measured MCU and real-flash pipeline with clock gating, and hardware-realizable lookback results with chosen structures reported):

| Reject | Major revision | Minor revision | Accept |
|---|---|---|---|
| 15 | 45 | 33 | 7 |

The remaining risk after that would be M4 (one night, weak detector) and the presentation.

---

## 7. Single most valuable change

Replace the modelled system comparison with a measured one. Run the firmware detector on a real Cortex-M4 node with a real serial NAND, and run the datapath with double buffering (or report non-overlapped timing) against that same flash, with time and current measured per page. Re-base the energy budget on a real 24 kHz recorder, including recording power.

This single change turns the paper from "a modelled accelerator for an operation energy allows once a day" into a sensor-system result that Sensors J can evaluate. It also settles whether the hardware contribution survives at all.
