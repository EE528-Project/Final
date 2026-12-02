# Review A2: problem/SLO, system definition, punchline and argument (ARGUMENT.md sections 25-26; context 22-24)

Reviewer role: IEEE IoT-J (also TVLSI / TCAS-I), with background in sensor-network deployments (Reventador OSDI'06, Lance, TSAR, PRESTO, Capsule), computational storage, and recursive STA/LTA triggering. Scope: problem definition, SLO, system definition, punchline, argument chain. No results reviewed. Evidence quotes were checked against `tmp/me/paper/refs/deploy/volcano_osdi06.pdf` (page numbers below are PDF page indices; proceedings page numbers differ).

---

## 1. Summary

The planned paper targets remote, battery-powered geophysical field nodes (primary class C1: 3-component geophone plus infrasound at 100 Hz, 1 Gbit SPI NAND holding about 2 days, LoRa or satellite IoT link). Raw data cannot go over the link, so an analyst sends trigger queries with parameters chosen at query time (filter, detector, time constants, threshold, start policy). The node re-runs a first-order recursive trigger (running mean or recursive STA/LTA) over its flash log and returns an 8-byte-per-candidate event list. The claim is that this matches a streaming trigger's recall within a tolerance only if each page's recursive state is warmed up on earlier pages. A staggered m-slot schedule provides that warm-up at a bounded extra read cost per query, and it makes each page's answer bit-identical across all queries that cover the page. Hardware is now an optional implementation, relevant only for high-rate streams (C3).

---

## 2. Problem and SLO

### 2.1 Is the deployment credible?

Raw infeasibility is the strongest part. C1 produces 69 MB/day. That is about 120x the EU868 1% duty-cycle volume at SF7 and about 670x the 20%-energy volume. Lossless seismic compression (Steim-type, 2-3x) does not change the conclusion, so the "raw cannot be sent" premise is robust.

The rest of C1 is much weaker than the text suggests.

- **The cited exemplar is not a LoRa-class node.** Reventador used CC2420 multihop links plus FreeWave long-haul modems, with "less than 100 Kbps when accounting for MAC overhead" (p.2). Per node, it buffered 1 MB of flash as "a circular buffer storing approximately 20 min of data" (p.4). Its nodes ran on "two D-cell batteries with a lifetime of approximately 1 week" (p.3). That is about 23 kJ/day, roughly 300x the 74 J/day budget used here. As far as I can tell, 74 J/day equals two AA cells over one year (27 kJ / 365). So the exemplar shares the trigger-then-fetch pattern but not the link class, the archive depth, or the energy regime. It shows that the pattern exists. It does not show that C1 exists.
- **The 74 J/day budget is not credible for a 4-channel, 100 Hz geophysical node.** Seismology requires GPS-disciplined timing to about one sample (Reventador: 10 ms, p.2). A low-noise multichannel sigma-delta front end plus GPS discipline alone is likely to exceed 0.86 mW average. If the real budget is 10-100x larger, the energy SLO (S3) does not bind for C1, and section 22 already shows it barely binds even at 74 J. The radio argument survives, because link capacity is set by duty cycle as well as energy.
- **Do real temporary geophysical deployments use LoRa-class links without continuous telemetry?** To my knowledge, mostly not. Temporary seismic deployments fall into two well-established modes. (i) Autonomous loggers or nodal geophones have no telemetry and are retrieved after weeks to months. They carry tens of GB, so their archive covers the whole campaign, not 2 days. (ii) Hazard-response stations (for example, volcano crisis deployments) use continuous telemetry such as spread-spectrum radio, cellular or VSAT, because hazard decisions need waveforms. LoRa and satellite IoT appear mainly in research prototypes, low-cost MEMS networks, and state-of-health channels. The closest established precedents for "on-board detection plus remote request of buffered data over a narrow link" are, as far as I know, ocean and polar systems (for example, Iridium-linked floats with on-board detection that send selected segments and accept requests from their buffer) and dataloggers with ring-buffer backfill over limited links. Those systems fetch raw data on request. They do not re-run triggers. The authors should verify and cite such systems; they are both the best support for C1 and the obvious baseline.
- **Would an analyst re-query rather than wait for retrieval?** For research science, no. The analyst will retrieve full-resolution data and run modern pickers (template matching, ML pickers) that are far better than a node's STA/LTA. An STA/LTA event list from the node has little value once retrieval is scheduled. For hazard assessment at a site with no telemetry, yes, plausibly. Example: "a swarm started today; has small-event rate been rising over the last 2 days at this site?" This is answered by event counts and times under a new threshold or band, which is exactly Q-b. That case is the paper's real motivation and should be stated explicitly and quantitatively: time to answer by re-query (hours) versus time to a site visit (days, limited by weather and hazard). It is also the case where observatories usually rush in telemetered stations, so the paper must argue the gap ("telemetry-poor hazard sites") rather than assume it.
- **The archive size is the authors' engine choice, not a deployment fact.** A 1 Gbit NAND gives C1 about 2 days, while any real logger carries 32 GB or more of SD or eMMC. A reviewer will ask why a geophysical node keeps only 2 days. If the archive is larger, Q-b over "the whole archive" changes meaning, and the energy and read terms change with it. Either justify 1 Gbit (cost, power of raw NAND versus SD) or parameterize the archive depth.

### 2.2 Query types

- **Q-a (event-window query).** This is well founded in the volcano pattern of base-station-initiated fetch after a global trigger: "the base station attempts to download the last 60 sec of data from each node" (p.3) when 30% of nodes trigger within 10 s (p.4). However, Reventador fetched raw windows, not event lists. When an external catalog already gives the event time, it is unclear why the analyst wants a trigger answer rather than the waveform. The value has to be argued explicitly. A plausible argument: an 8 B event list per node answers "which nodes saw it, and when" for association, at about 1/6000 of a 48 KB raw minute. Note also that an STA/LTA onset is a biased arrival pick, which limits its use for location.
- **Q-b (full re-query).** The authors honestly label this an assumption. It is the load-bearing query type, because only Q-b over days is impossible by any raw-fetch scheme. Yet its frequency, its user and its decision value carry no evidence. In addition, 25.2 says Q-b frequency is "bounded by energy (X95)", while section 22 shows a C1 scan costs 0.2-0.3% of the daily budget. Energy does not bound Q-b in C1; the analyst's need and the radio do. This is an internal inconsistency.

### 2.3 SLO values S1-S6

- **S1 (accuracy, candidates at most (1 + δ) times the stream count at recall R*).** This is reasonable as a fidelity SLO, because the reference is the same trigger run as a stream. Two problems remain. (a) Recall requires ground truth, and catalogs such as AVO's are incomplete for M < 0, so "false" candidates may be real uncatalogued events. That inflates candidate counts in a way that may differ between start policies. (b) δ = 0.05 and R* = 0.95 are declared, not derived. That is acceptable only if sensitivity results (0.90, 0.99; δ of 0.02 and 0.10) appear in the main text.
- **S2 (radio, 20% of B_link).** Fine as a definition. The coupling to the energy budget is only as good as the 74 J figure.
- **S3 (energy, query processing at most 10%).** Not binding in the primary class under the authors' own numbers (section 22: 0.2-1.2% per scan, even for firmware). An SLO that every baseline meets cannot motivate a design.
- **S4 (latency).** Borrowing "minutes, same order as Fetch 186 s" is not valid. That median was for downloading 60 s of raw data over about 100 kbps multihop, with 94 s at 1 hop and 409 s at 6 hops (p.8). Over LoRa, the latency of a query is dominated by downlink availability. For example, LoRaWAN class A only receives after an uplink, so "minutes" requires frequent uplinks or class B/C, which costs energy. Derive S4 from the user's decision cadence instead. The authors already concede S4 may not bind; then do not make it an SLO.
- **S5 (consistency, query-shape invariance plus bit-exact host replay).** The bit-exact part is satisfied by any deterministic algorithm whose query boundaries the host knows. Only shape invariance is distinctive, so S5's justification must carry the whole contribution of proposition C (see section 5).
- **S6 (reads at most q + c).** This is a design property restated as an SLO. It encodes the solution, so it is circular as a requirement (see section 5).

### 2.4 Does the cited volcano evidence support the claims?

The evidence supports the claims partly, and the quoting is slightly loose.

- "Detection about 1-5% because of a fixed EWMA setting" overattributes. The 1% figure is network-level: 7 global triggers versus 589 expert-picked events (p.7). That figure includes the 30% quorum, node and base-station downtime, geophone sensitivity, and sampling disabled during Fetch (24% of events fell in Fetch windows, p.7). The 5% figure only partly corrects for these. The authors' own replay is more telling: "using our algorithm with these same parameters on the broadband data ... detects only 101 events" of 589, about 17% (p.7). The diagnosis is introduced with "we believe" (p.7). Quote all of this precisely. The parameter-failure point still stands at 17%.
- Section 22 says they "could not change it in the field". The paper says "We did not experiment with modifying them in the field" (p.7). The base station could "set various software parameters", and Deluge allowed over-the-air reprogramming (p.3). So forward re-tuning was available. The real gap is retrospective: past events missed under the old parameters cannot be recovered, and with a 20-min buffer they never could be. This sharpens the paper's motivation, but it removes the punchline's "not the deployment" contrast.
- Section 25.1 reads "up to 5 per day ... an hour". The paper says "between 0 to 5 global triggers per hour" and "up to 5 ... an hour" (p.6). Fix the wording.
- Cite proceedings page numbers (for example, p.388 for Fetch latency), not PDF indices.

### 2.5 Weakest assumption

The existence of a user who (a) operates a hazard-relevant geophysical site with no continuous telemetry, (b) has a LoRa or satellite-IoT downlink to the node, and (c) needs re-parameterised trigger answers over past days before retrieval often enough to matter. Q-b frequency is the visible tip of this assumption; the user and the site class are the base.

---

## 3. System definition

### 3.1 Consistency with the SLO

- **The byte-budget mode breaks R2.** 25.2 allows θ to contain "threshold or byte budget". A byte budget enforced inside a query is a global top-K over the query's pages, so the answer for page k depends on which other pages are in the query, which violates S5/R2. Either the budget must first be converted to a threshold (two passes, or a host-side mapping), or byte-budget queries must be exempted from S5. This is a definitional contradiction to fix now.
- **Hardware has no SLO to serve in the primary class.** The engine is "firmware or hardware". Under C1, S3 and S6 are met by firmware at about 1% of budget, so the hardware has no SLO to serve there. Keeping it in the system definition invites the question of why it is there.
- **Archive retention versus Q-b horizon.** A 2-day ring means a Q-b issued after a 1-day link outage covers only 1 day of the period of interest. The SLO needs a retention or overwrite statement.

### 3.2 Missing pieces

1. Downlink and query transport: MAC class, query scheduling, θ encoding size (16 taps x 16 bit plus parameters fits a LoRa payload, but say so), retries, and multi-node fan-out. Q-a is usually a multi-node question, as in Reventador's 30% quorum.
2. Network-level association: the host merges event lists from N nodes. This is the actual product an analyst uses, and the only place where S5 consistency has a user-visible effect.
3. Timing: GPS discipline, the timestamp in the spare descriptor, and drift. Reventador spent a whole section on time rectification (Section 7); a seismology reviewer will check this first.
4. Recording during query (NAND busy, buffer pressure). Reventador lost 24% of events because sampling was disabled during Fetch (p.7). That is the exact precedent, and it must be addressed.
5. Low-bandwidth products that already exist, used both as context and as a baseline: RSAM/SSAM-style band-amplitude summaries sent continuously within 1-2 B/s. This also links to the "write-time sketch" start policy already listed.
6. Sample format: Reventador notes that 24-bit is typical (p.2), while C1 assumes 16-bit. Justify it, or show how page length and archive depth change at 24-bit.
7. How the analyst chooses θ without labels (host-side tuning on fetched windows or a nearby station), since S1 is an evaluation metric and not an operating knob.

---

## 4. Punchline

> *Re-run the trigger, not the deployment: a remote field node that keeps its raw log can answer later, re-parameterised trigger queries with the recall of a streaming trigger, provided each page's recursive state is warmed up on earlier pages; a staggered schedule does this for L extra page reads per query and gives every query that covers a page the same answer.*

It is far more specific and defensible than v1 and v2, because the hardware overclaim is gone and the mechanism is named. Remaining issues:

- **"not the deployment".** Nobody redeploys to change trigger parameters. Reventador could set parameters remotely (p.3), and the standard alternative is retrieval followed by offline reprocessing. The true contrast is "before retrieval". As written, this is a straw contrast, and a seismologist will notice.
- **"with the recall of a streaming trigger".** This is true only within δ, at a chosen L, and conditional on time constants. Warm-up error contracts as (1 − 1/T_s)^{WP}. With P = 2048 and L = 2, that is about 0.26 for T_s = 30 s at 100 Hz (3000 samples), and about 0.5 for T_s = 60 s. So "L = 2" is not a universal constant: the required L scales with T_s/P, and for C3 (24 kHz, page = 85 ms) it becomes hundreds of pages. The punchline hides this.
- **"provided ... warmed up".** As written, this reads as a sufficient condition. Finite warm-up is approximately sufficient, and the necessity (that page-local start loses recall) is event-shape dependent; Ridgecrest shows -0.014.
- **"for L extra page reads".** Exact only for s = 1 (m = L + 1). In general the extra reads are W(a) + 1 ≤ L + s (section 23).
- **"gives every query that covers a page the same answer".** Correct, but only for a fixed (L, m, s), and "same" does not mean "the stream's answer".

**Improved version (one sentence, testable):**
*Re-trigger the archive before retrieval: a telemetry-poor seismic node can answer re-parameterised STA/LTA queries over its flash log with an event list whose candidate count stays within δ of a streaming trigger at equal recall, provided each page's recursive state is warmed up over about T_s ln(1/ε) samples of preceding data; a staggered m-slot schedule does this for at most L + s extra page reads per query and makes every page's answer independent of how the query is cut.*

---

## 5. Argument chain

**Step 1 (fixed trigger fails, raw cannot be sent, so set θ at query time and answer on node).** Raw infeasibility is sound. "Fails" should be quoted as in 2.4. Hidden assumption: the remedy is retrospective re-detection. Forward re-tuning by downlink fixes the future and was available at Reventador. State that the requirement is coverage of already-recorded data before retrieval.

**Step 2 (SLO to requirements).** S1 to R6 and S5 to R2 are fine. **S3 and S6 to R3 is circular:** S6 is R3 written as an SLO, and S3 does not bind in C1 (0.2-1.2% per scan). R3 must instead be derived where it binds: Q-b over C2/C3 archives, where per-page restart (keep-bit, q(L + 2)) would multiply reads by L + 2 in a regime where scans cost 2-9% of budget each (section 22 table). Otherwise, state honestly that in C1 the binding constraints are radio (S2) and fidelity (S1), not reads.

**Step 3 ("necessity": the remaining design variable is the start).** This is not a logical necessity. The authors' own section 9 concedes that a θ-independent write-time sketch (raw autocovariance, RMS scale) gives nearly exact state for arbitrary h, so "cannot store the state" is a write-cost argument, not an impossibility. The chain must say "under the write-cost regime of X64b, the start is the remaining variable", and present the sketch as a costed alternative, not as excluded.

**Step 4 (proposition A).** The endogenous-start mechanism is plausible, but warm-up of recursive STA/LTA before the analysis window is textbook practice in seismological processing; no practitioner starts an LTA from the window under test. Page-local start is therefore close to a straw baseline for a seismology audience. The non-obvious content is (i) how much warm-up is needed for a decision (as opposed to state convergence), and (ii) doing it under R2 and bounded reads. The AVO prediction is also not crisply derived. 92% of events are M < 0, and weak events add little energy to start statistics, so the mechanism (δ grows with in-page event energy) points toward small loss. The "near-threshold u" argument (proposition C (iii)) points toward non-negligible loss. State the predicted magnitude from proposition C before running, not only the sign. Also, the prediction metric ("page-local − stream < 0, CI upper < 0") is not the S1 metric (candidate ratio at R*). Use one metric throughout.

**Step 5 (proposition B, finite window).** Reasonable, and good to have. Make the comparison fair: same reads, same state memory budget, and window length chosen optimally for the event class, not fixed at ≤ LP/2.

**Step 6 (proposition C, schedule).** The proof in section 23 is clean. However, the key missing baseline is the **trivial continuous warm-up run**: one state, started L pages before the query start a, and run through to the end. It costs q + L + 1 reads, meets S1 (same contraction bound), and meets S3/S6. It differs from the staggered schedule only in violating R2: the answer for page k depends on a until the warm-up error falls below the decision margin, and integer truncation may leave a persistent 1-LSB offset. So proposition C's entire value over the trivial baseline is R2. The paper must therefore (i) justify R2 by user-visible harm (overlapping Q-a windows from multiple analysts, merged multi-node association, host caching), and (ii) measure the decision-disagreement rate of the continuous run across random query cuts. If that rate is about 0, R2 is nearly free and C is a minor point; if it is non-zero and changes association outcomes, C has teeth. Keep-bit (q(L + 2)) is the wrong primary comparator; it is a straw man in reads.

**Step 7 (implementation).** Consistent with section 22, but it leaves hardware with no role under the primary class. For IoT-J, move it to a short "implementation cost" subsection or an appendix.

**Planned confirmations, judged as tests of the propositions:**

- A on AVO Iliamna, then a second volcano: right direction. Caveats: (a) AVO stations are telemetered, so the data is a signal proxy; say so. (b) Handle catalog incompleteness, for example by analyst re-review of a random sample of unmatched candidates, or by using an enhanced (template-matched) catalog as truth. (c) Run the smoke on disjoint data with the go/no-go rule fixed beforehand, as planned.
- B on AVO with finite window: right test.
- C: bit-exactness and the read formula are already established, but they test only correctness of the proof, not the value of R2. Add the continuous-run disagreement test above.
- Missing confirmations: (1) the Q-b user value, comparing event-rate time series from re-query against RSAM/SSAM summaries and showing that re-query resolves small-event rate changes that band summaries miss; (2) the L required versus T_s (the scaling), not only L = 2; (3) an end-to-end node energy breakdown from a real node power budget, not 74 J.

---

## 6. Top 5 concerns that would cause rejection at IEEE IoT-J (ranked)

1. **The primary deployment is asserted, not evidenced.** LoRa or satellite link, no telemetry, 2-day archive, 74 J/day, and an analyst who re-queries: no real deployment matches this combination, and the cited exemplar differs in link (about 100 kbps), archive (20 min), energy (about 300x) and operation (raw fetch). *Fix:* build a deployment-class table from real systems with cited numbers (autonomous nodal arrays, Iridium-linked floats and polar stations with on-board detection and buffer requests, LoRa seismic or infrasound prototypes, observatory practice for rapid deployments). Recompute the daily budget from a real node power breakdown (ADC, GPS discipline, MCU, NAND, radio). Name the user scenario (retrospective small-event rate before retrieval at telemetry-poor hazard sites) and the time-to-answer versus site-visit trade-off.
2. **The SLO encodes the solution, and the cost SLOs do not bind in the primary class.** S6 equals R3; S3 holds for every baseline in C1; S4 is borrowed from a 100 kbps raw fetch. *Fix:* keep S1, S2 and the shape-invariance part of S5 as the C1 SLOs; derive the read and energy constraints only where they bind (C2/C3 Q-b) with numbers; drop or derive S4 from the decision cadence; remove S6 as an SLO and present it as a design result.
3. **The decisive baseline is missing, and R2 carries the novelty alone.** Against the trivial continuous warm-up run, the staggered schedule gains only R2. *Fix:* add that baseline, plus write-time sketch/RSAM, raw-fetch-on-request with host processing, and finite window. Quantify how often the continuous run's decisions differ across query cuts, and show a user-level consequence (for example, an association or count difference in a multi-node merge).
4. **Novelty relative to the sensor-network canon and seismological practice.** Querying archived raw data on nodes over constrained links (TSAR, PRESTO, Lance, Capsule), and warming up an LTA before an analysis window, are both known. A reviewer will see "warm-up plus overlapped scheduling". *Fix:* position explicitly. Lance and PRESTO fetch or summarize with functions fixed at write time; this work re-executes a stateful trigger with query-time θ under shape invariance and bounded reads. Give the formal results (S1 proof, required L ≈ T_s ln(1/ε)/P, decision-level bound from proposition C) as the core contribution, and drop "the remaining design variable is the start" as a necessity claim.
5. **Validity of the evaluation design for C1.** Problems: catalog incompleteness biases recall and candidate counts; the AVO network is telemetered; the sign of the predicted page-local loss for weak events is ambiguous; the prediction metric does not match S1; one volcano carries the primary claim. *Fix:* fix the metric to S1 (candidate ratio at R*, with CIs), state the predicted magnitude from proposition C beforehand, use at least two volcanoes plus one structural or landslide dataset, audit unmatched candidates, and report results as functions of T_s and L.

(Sixth, not ranked: the byte-budget θ mode contradicts R2/S5; fix the definition now.)

---

## 7. Verdict probabilities (if delivered as defined, with a solid evaluation)

| Venue | Reject | Major | Minor | Accept |
|---|---|---|---|---|
| IEEE IoT-J | 25% | 50% | 20% | 5% |
| IEEE TVLSI | 60% | 30% | 8% | 2% |

- **IoT-J:** the framing now fits (remote IoT node, LoRa budget, on-node analytics with a clean consistency proof), but the deployment premise and the thin margin over a continuous-warm-up baseline will draw a major revision at best unless concerns 1 and 3 are fixed. With those fixed, I would expect reject to fall to about 15%.
- **TVLSI:** the paper itself states that hardware is unnecessary in the primary class, so TVLSI reviewers will find no architectural necessity or circuit contribution and will reject it as out of scope.

**Comparison with the earlier "on-device architecture" version (assumed TVLSI 40% reject, IoT-J 25%).** For TVLSI this version is clearly worse (about 60%), and that is expected and correct: the authors' own feasibility check (section 22) removed the hardware necessity, and this version is honest about it. For IoT-J the reject probability is about the same (about 25%), but the risk is better placed. The earlier version could be rejected for an unsupported hardware-gain claim, which cannot be fixed without new measurements on real NAND or silicon. This version's main risks (deployment evidence, baselines, SLO derivation) can be fixed with literature, analysis and replay experiments. So the expected outcome after revision is better at IoT-J. Pursue IoT-J and stop spending effort on TVLSI positioning.
