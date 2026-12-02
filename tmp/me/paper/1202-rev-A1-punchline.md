# Review A1: punchline and system definition only (ARGUMENT.md sections 20, 19, 1-4)

Reviewer role: IEEE TVLSI / TCAS-I / TCAD architecture-implementation reviewer, also familiar with IEEE IoT-J, computational storage (Summarizer, INSIDER, Biscuit, Active Flash) and sensor archives (TSAR, Capsule, MicroHash, StonesDB). Scope: the punchline (20.1), the system definition (20.2), requirements R1-R8 (20.3), claims C1-C3 (20.4), and the reasoning in 19.1-19.12 and 1-4 that leads to them. No experiments or results are reviewed.

---

## 1. Summary (in my own words)

A battery-powered node with several sensors at different sample rates appends raw samples to an SPI NAND log, either as per-stream pages linked through metadata in the spare area or as block-interleaved pages described by a layout descriptor. After recording, a host repeatedly sends queries (stream set, time interval, detector parameters theta = FIR taps, detector type running-mean or STA/LTA, time constants, threshold k) over BLE. A fixed-function read-path engine reads each page once into a buffer, de-interleaves by stride, runs FIR plus an adaptive recursive (EMA-type) detector, and returns candidate events plus short raw windows to a host-side second-stage classifier. The authors argue that the only free design variable left by their requirements is how the recursion is initialised at the start of each page, that page-local initialisation loses recall unpredictably across signals, and that a set of staggered state "slots" lets a lookback of L pages warm the recursion at a cost of q + L reads per query (instead of q(L+1)), with per-page processing kept below the flash read time. Claimed contributions: (C1) the problem and its consequence (exogenous warm-up must be the default), (C2) the layout-aware slot-based read-path engine, (C3) an evaluation against a same-process RV32IM core, including recall-constrained bytes, reads, read disturb and layout trade-offs.

## 2. Is the problem real and important for an architecture venue?

**Who is the user?** The definition never names one. Section 19.2 says the "same chip goes into an ECG patch, vibration, acoustic and seismic node", which is a market statement, not a user. An architecture paper can survive a thin user, but here the whole requirement chain (R1 query-time theta, R2 query-shape invariance, R3/R8 bounded reads) is derived from a usage pattern (many later, re-parameterised queries on archived raw data), so the usage pattern has to be credible.

**Credibility of each element of the scenario:**

- *Battery node, raw cannot be radioed.* Plausible for high-rate signals (24 kHz audio) over BLE/LoRa. But the comparison "one night of raw = 4x the daily budget" (296 J vs 74 J) is a design point the authors chose, not a law; it depends on radio choice, data rate and duty cycle. For the 250 Hz ECG and 100 Hz accelerometer streams in the same example node, raw transmission is cheap, so the argument holds only for the high-rate stream.
- *Queries after recording, several times, theta unknown at write time.* This is the weakest assumption. The host talks to the node over BLE, i.e. someone or some gateway is within roughly 10-100 m. In real deployments of exactly this kind of node (acoustic recorders, seismic nodal arrays, Holter-type ECG loggers, vibration loggers) the data are retrieved physically (SD card swap, docking, USB/Wi-Fi bulk offload at a service visit) and all exploratory, re-parameterised analysis happens offline on a workstation. The paper must explain why a person/gateway that is close enough for BLE cannot bulk-offload, and why the analyst would explore detector parameters over a radio link rather than on the full data. Without a named deployment in which the node is reachable by a low-rate link but not physically and not by a high-rate link, and in which the analyst repeatedly re-queries old data, a reviewer will call the scenario constructed to make the architecture necessary.
- *Who sets k to meet R*?* The objective (19.10) is "recall_s >= R* per stream, minimise bytes". At query time the user has no labels for the archived data, so they cannot know the recall of a given k. Held-out calibration (X41) is an evaluation device, not something a field user can do. The objective is therefore an evaluation metric, not an operating principle of the system, and the definition should say so.
- *Signal unknown at chip design.* Credible as a product argument, but the engine is fixed to band-pass FIR plus energy/EMA threshold (running mean or STA/LTA). This is "unknown signal within one detector family". The authors themselves record that the signals with the largest losses (BirdVox, NBM, whale units) cannot reach R* at reasonable byte budgets (19.10), and that large real-event losses outside animal calls have not yet been shown (19.11). The generality is therefore of the hardware's parameter space, not of the detection quality.
- *Multi-sensor flash log.* Credible and well argued as a storage model (19.7-19.9; miniSEED, EDF, interleaved formats are good anchors). But the engine processes streams one after another; interleave support (stride replay, per-channel state) is listed as RTL still to do (20.4 C2). It is currently a definition item, not a design.

**Is it important for an architecture venue?** Only if (a) the query workload is frequent enough that the engine's energy/latency matters in total node energy, and (b) the engine is non-trivial. Section 19.12 itself states that roughly one full-night scan per day is the energy limit (X95). With one scan per day plus a handful of point queries, per-day engine energy is likely a small fraction of the sensing + writing + radio energy. The paper must show the Amdahl picture: daily node energy split into sensing, ADC, flash write, flash read, compute, radio (candidates + W2 windows), sleep. If compute is a few percent, replacing firmware with a datapath does not matter for battery life, regardless of the per-page speedup.

**Weakest assumption (one):** that a field user repeatedly issues new, re-parameterised queries over archived raw data through a low-rate radio link, rather than retrieving the data. Everything else (R1, R2, R3, R8, the slot structure) follows from it.

## 3. Novelty against prior art

**Genuinely new at the architecture level (as defined):**
- The explicit statement that a query-time-configured *recursive* detector executed per page on a read path has an initialisation problem with a query-consistency requirement (R2), and the formulation of warm-up start positions as a fixed function of page number so that answers are query-shape invariant. I have not seen this pair (query-shape invariance + recursive state warm-up) stated for in-storage/near-data processing.
- The staggered-slot family (m slots, stagger s = ceil(L/(m-1)), reads q + L + s - 1) as an area/read Pareto, programmable at query time. This is a clean small idea.
- Treating the page layout descriptor (per-stream vs block-interleaved) as an engine parameter on an embedded sensor log.

**What a reviewer will call incremental or folklore:**
- *Lookback warm-up itself.* Padding a segment with preceding data to let an IIR filter or STA/LTA settle is routine in seismology (segment overlap/padding before STA/LTA triggering), in block-based audio processing, and in overlap-save. "Read L pages before the interval" will be seen as the obvious fix; the paper's novelty rests entirely on the slot-sharing implementation and on R2, not on the idea of warm-up.
- *Slot sharing.* L+1 staggered instances of a recursion sharing one filter output is structurally the pane/shared-sub-aggregate idea from sliding-window aggregation and the staggered-instance trick in block-parallel IIR. Each slot is a state register plus an EMA updater. In hardware terms this is a small replication of an accumulator; TVLSI reviewers will ask what is architecturally hard about it.
- *Computational storage.* INSIDER and Biscuit already provide programmable, stateful per-request kernels in the read path; Summarizer and Active Flash do in-storage filtering. The authors' difference claim (20.4 / table 4: "stateless or reset per request") is true in the narrow sense that those systems did not address cross-request state consistency for recursive kernels, but the read-path filtering engine as such is not new; it is a scaled-down embedded instance. Data-center vs battery node is a difference of setting, not of architecture.
- *Sensor archives.* TSAR, MicroHash, Capsule, StonesDB index or summarise at write time; the authors' difference (R1: theta not known at write) is correct, but the authors also keep a write-time sketch as one of their own start policies, so the boundary is blurred.
- *Streaming detector ASICs / MCU firmware / FPGA event detectors.* An FIR + EMA + compare datapath is the textbook front end of every low-power event detector (ECG QRS front ends, seismic STA/LTA triggers, acoustic wake-up detectors). Showing that such a datapath is much more energy-efficient than an RV32IM core running the same loop in firmware is expected by construction and will not count as a contribution at TVLSI. The relevant baselines are a DSP-capable MCU (Cortex-M4F/M33 with CMSIS-DSP, Cortex-M55 with Helium), a RISC-V core with a small custom instruction or packed-SIMD extension, and an existing streaming detector ASIC re-fed from flash.

**Net:** the novel part is the problem framing (R2 + recursive state on a read path) and a modest, elegant hardware structure. The engine datapath, the use of read-path filtering, and warm-up per se are not new.

## 4. Internal consistency of R1-R8 and the objective

1. **R4 is a design choice presented as a requirement, and it creates the problem the paper then solves.** Finite-memory detectors (boxcar STA/LTA, sliding-window CFAR with a window spanning W samples, FIR-only energy estimators) give answers that are exactly a function of a bounded window. With an L-page window they satisfy R2, R3 and R6 *exactly by construction* against their own streaming reference, with no initialisation problem at all. The authors' own finding that the decision needs only 1-2 pages of history (section 0) makes a 2-page finite-window LTA a direct competitor. The definition must justify why the detector must be recursive (area/memory of a long boxcar? detection quality of exponential vs boxcar weighting? compatibility with existing field detectors?) and include the finite-window detector as a baseline. Otherwise a reviewer will say the problem is self-inflicted.

2. **R6 vs the punchline.** In section 2, R6 is decision-level equality with the streaming detector. In 20.3 it has become "same recall as the stream detector", and the evidence is a byte ratio of 0.99x (0.96-1.02) on seven designed signals. Lookback with finite L is a convergent approximation, not an equality. R6 needs a stated tolerance (e.g. recall difference <= delta at matched bytes, over a declared signal suite), and the punchline must not claim more than that tolerance.

3. **R8 does not do what it says.** Read disturb is driven by cumulative reads per block between reclaims, i.e. by query *rate* and hot-spot concentration, not by reads *per query*. "Constant reads per query, even on hot blocks" does not bound per-block reads per day. Moreover, by 19.12 the policies differ only in hot-block point queries by at most (L+1) = 3x, and SLC SPI NAND read-disturb limits are typically very large compared with a few queries per day. As written, R8 is either redundant with R3 or mis-specified, and it is likely not a binding constraint for this workload at all. Either quantify it (N_rd from a cited source, query-mix model, days to reclaim) and show it binds somewhere, or drop it from the requirement list and mention it as a secondary benefit of slots over keep-bit.

4. **R7 vs the objective.** R7 says signal- and layout-agnostic; the objective says recall >= R* per stream; 19.10 admits that some signals cannot reach R*. So R7 can only mean "the hardware accepts any stream and layout", which is a property of programmability, not of the result. State it that way. Also, layout-agnosticism is a requirement the current design does not yet meet (interleave RTL not done).

5. **Two objectives.** 20.2 lists the objective as "minimise bytes B subject to per-stream recall" and the cost as "node energy = reads + datapath + radio(B)". These are different optimisations: a policy with more reads and fewer false alarms can win on bytes and lose on energy, or vice versa. Pick one primary objective (node energy subject to per-stream recall, with bytes as its radio term) and make bytes a reported component.

6. **R5 is about time, the motivation is energy.** "Processing hidden under the flash read" is a latency/throughput property. For a battery node the question is energy per query. A slower firmware loop at lower power could still be competitive on energy if the core sleeps the flash. R5 should be restated as an energy condition (compute energy per page << flash read energy per page), or the paper must show that time and energy move together here.

7. **R2 and R3 interact with the stagger.** With m < L+1 slots the reads are q + L + s - 1 and the warm-up varies between L and L+s-1 depending on page position. R2 still holds if start positions are a fixed function of page number, but then answers for a page depend on the slot configuration (m, s), which is part of the hardware, not of theta. Either fix (m, s) as part of theta (so two nodes with different m answer identically only if configured identically) or show the answer depends only on L. As written, R2 is "same answer for any query on the same node configuration", which should be stated.

8. **Missing requirements that a reviewer will expect:**
   - Concurrency: does recording continue while a query runs? NAND busy time, MCU buffer pressure, and query preemption must be specified, since the node is a logger.
   - Power-loss / log consistency and bad-block handling, given that the spare area now carries the stream chain (prev-page address). ECC on the SPI NAND reduces user-available spare bytes; the descriptor size must fit what is actually user-writable with ECC enabled (the authors flag this as unchecked in 19.9).
   - Latency SLO per query (section 17 had one; it is absent from 20).
   - Second-stage contract: W2 fixed or per query? The output byte count depends heavily on W2; it should be part of theta.
   - Multi-stream query scheduling (streams processed sequentially): R3 per stream or per query?

9. **Requirements the design may not need.** R8 (see above). The full four-policy menu (page-local, sketch, warm-up keep, slot lookback) under one datapath: the definition justifies keep-bit and sketch mostly by read disturb and hot-block point queries, which may be non-binding. If they stay, show a workload where each one is the best choice; otherwise they are configurability for its own sake.

## 5. The punchline

> *Query the archive, not the stream: an on-device first-stage engine answers any later, reconfigured query over a multi-sensor flash log with the recall of a streaming detector, its processing hidden under the flash read and its reads bounded per query.*

**Accuracy and defensibility, word by word:**
- "Query the archive, not the stream": a slogan that does not name the contribution. It suggests a data-management paper. The actual insight (exogenous warm-up of a recursive detector at constant extra reads) is absent.
- "any later, reconfigured query": overclaim. Only queries within one detector family (band FIR + running-mean or STA/LTA threshold) with bounded taps and time constants. Not "any".
- "multi-sensor flash log": overclaim at present; streams are processed sequentially and interleave is not implemented. If kept, it must be built and evaluated.
- "with the recall of a streaming detector": overclaim. It is approximate recall equivalence within a tolerance on a tested suite; and for the hardest signals neither engine nor stream reaches R*. Also, page-local reaches the same recall on many signals, so the phrase does not distinguish the contribution unless it says "on every signal, including those where page-local loses".
- "processing hidden under the flash read": defensible if measured, but it is a latency statement; reviewers will ask for energy.
- "reads bounded per query": weak. q + c is trivially satisfied by page-local processing too (R1-R5 are all satisfied by page-local, as the authors note in section 2). The distinguishing fact is q + L instead of q(L+1) for exogenous warm-up.

**Proposed alternatives:**
1. *Re-running an adaptive detector over a sensor flash log with query-time parameters loses recall unpredictably unless its recursion is warmed up on earlier pages; a staggered-slot read-path engine provides that warm-up for L extra page reads per query, keeps per-page processing under the flash read, and gives query-shape-invariant, bit-exact answers.*
2. (shorter) *Query-time adaptive detection on a sensor flash log: exogenous warm-up for q + L reads, query-shape invariant, flash-bound.*

If the same-process comparison ends up being the headline, append the measured factor ("at N x lower energy per page than a same-process RV32IM core with DSP extensions"), and only with a strong baseline.

## 6. Top 5 concerns that would lead to rejection (ranked)

1. **Motivating scenario not credible / Amdahl not shown.** BLE-reachable node + raw not retrievable + repeated re-parameterised queries by a user who cannot label is not tied to any real deployment, and the daily query workload (about one scan per day) makes the engine's share of node energy possibly negligible.
   *Fix:* name one or two concrete deployment classes with numbers (link type and rate, revisit interval, archive size, query rate per day, who issues queries and how they set k), cite systems that actually do remote re-query on archives, and show a daily node-energy breakdown (sense, ADC, write, read, compute, radio, sleep) for firmware vs engine at the stated query rate. Show the query rate at which the engine changes battery life by a meaningful amount, and argue that real workloads reach it.

2. **Architecture contribution thin against obvious baselines.** Warm-up by lookback is folklore; slot sharing is a small replication of accumulators; datapath vs RV32IM is a strawman.
   *Fix:* (a) baselines: optimised firmware on a DSP-capable MCU (M4F/M33 with CMSIS-DSP; M55/Helium if possible), RV32IM + small custom instruction or packed-SIMD, naive lookback hardware (keep-bit, q(L+1)), and page-local hardware; (b) a formal statement and proof that the slot schedule satisfies R2 for all (L, m, s), with the read/area/warm-up closed form; (c) generalise the slot construction to the class of first-order recursive detectors (section 16) and show one non-trivial member beyond EMA/STA-LTA, so the structure is a family, not one circuit; (d) post-layout area/power breakdown showing what fraction the slots add.

3. **Recursion is a self-imposed requirement; finite-window detectors avoid the problem.** If a 1-2 page finite-window LTA gives the same detection quality, the initialisation problem and the slot structure are unnecessary.
   *Fix:* add a finite-window detector (boxcar STA/LTA or sliding CFAR with an L-page window, implemented with running sums) as a baseline in both accuracy (recall-constrained bytes on the suite) and hardware cost (memory for the window vs slot registers). Justify R4 by the outcome, not by assertion.

4. **Generality claims outrun evidence and definition.** The engine is one detector family; the signals that motivate loss either cannot reach R* or are animal calls; non-animal real-event losses are only synthetic injections; "multi-sensor" interleave is not built.
   *Fix:* restrict the claim to the detector class explicitly in the punchline and R7; build the suite by modality x event shape with real labelled events (at least two non-animal classes predicted to lose, as 19.11 already plans); report the worst case and the infeasible signals in the main table; implement and evaluate interleave (stride replay, channel x slot lanes, area vs C) or remove "multi-sensor log" and layout-agnosticism from the definition.

5. **No measured hardware energy; read disturb argued without data.** Energy claims rest on models (X64, X95) and pre-silicon estimates; there is no real NAND in the loop; read disturb is invoked without N_rd and is likely non-binding.
   *Fix:* measure on the FPGA board with a real SPI NAND and current measurement for the read+compute path (even if FPGA power is not ASIC power, it validates read time, buffer behaviour and read counts); report sky130 post-layout power with realistic switching activity from the actual query traces, including the page buffer SRAM; quantify read disturb with a cited N_rd and a query-mix model, and drop R8 if it never binds.

Secondary concerns: R2 depends on slot configuration (m, s), so it must be stated as "for a fixed engine configuration"; the bytes objective and the energy cost must be unified; W2 must be part of theta; recording/query concurrency and spare-area capacity with ECC must be specified.

## 7. Verdict if exactly this definition is delivered with a solid evaluation

**IEEE TVLSI (or TCAS-I):** reject 40 %, major revision 40 %, minor revision 15 %, accept 5 %.
Why: the datapath is small and conceptually simple, so TVLSI/TCAS-I reviewers will judge it on circuit/architecture novelty and measured silicon or post-layout efficiency against strong (DSP-capable) baselines, and the slot structure alone is a modest increment unless framed as a formally characterised family with a clear Pareto.

**IEEE IoT Journal:** reject 25 %, major revision 45 %, minor revision 25 %, accept 5 %.
Why: the system framing (multi-sensor log, query-time configuration, recall-constrained bytes, node energy) fits IoT-J better, but IoT-J reviewers will attack the deployment scenario and the daily energy share first, so the outcome hinges on concern 1 rather than on the hardware.
