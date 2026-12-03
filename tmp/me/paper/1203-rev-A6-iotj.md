# Review A6: IEEE Internet of Things Journal (simulated, first round)

Manuscript: "Re-Triggering the Archive Before Retrieval: Query-Time Recursive Triggers over the Flash Log of Telemetry-Poor Geophysical Nodes" (`paper/journal/main_iotj.tex`, 319 lines, commit cba058b 13:41 12/3; PDF 8 pages). Line numbers are .tex lines.

Files opened and checked: `results/X117_targeted_requery.md`, `results/X117_events.csv.gz` (recomputed), `results/X117_theta0.log`, `results/X117_theta0_sm16_curves.csv.gz` (recomputed), `results/X117b_targeted_requery.md`, `results/X117b_events.csv.gz` (recomputed), `results/X116b_obs_confirm.md`, `results/X116b_curves.csv.gz` (recomputed), `results/X111b_network_truth.md`, `results/X113_cross_theta.md`, `results/X114_link_share.md`; code `host/exp2/x117.py`, `host/exp2/sm16.py` (truth window); rules `SPEC/experiments.md` X117, X117b, X116b; `SPEC/CHANGELOG.md` 12:05-13:30 entries; `paper/journal/ARGUMENT.md` 43-45 headers; `git log` 09:24-13:41. I formed the view below before reading A5.

---

## 1. Claim summary

Telemetry-poor geophysical nodes (floats, ocean-bottom instruments, polar stations) should re-run recursive triggers over their flash archive with a configuration chosen at query time and send only an event list; in a new registered test on autonomous ocean-bottom seismometers, one 8-byte pick per cataloged earthquake recovered most visible earthquakes within a short-burst-data (SBD) share, against about a third for a trigger fixed before deployment. Because recursive state for an unchosen configuration cannot be stored, the start of each page's recursion is the design variable: page-local suffices when events do not dominate their page (earthquakes), short loud calls need a warm-up, and a warm-up started at a fixed function of the page number makes every page answer independent of the query cut (S5). A read-path datapath implements both starts bit-exactly on an FPGA with a flash emulator.

## 2. Decision probabilities (first-round IoT-J)

| Outcome | Probability |
|---|---|
| Reject (incl. reject and resubmit) | 0.27 |
| Major revision | 0.60 |
| Minor revision | 0.11 |
| Accept | 0.02 |

Since A5: X117/X117b measure, for the first time, a gain of querying the archive over the pre-deployment trigger on C1-type data, reported with its failed sub-predictions; the A5 text fixes (per-station OBS ratios, X115 verdicts, X75 predictors, Prop. A wording, Cascadia data statement) are in. That lowers reject slightly. It does not move the paper to minor because of M1 below, the 8-page length (Section 6), and new labeling errors in exactly the new headline numbers (Section 4).

**Single biggest reason:** the measured IoT gain does not depend on what the paper contributes. X117 shows that low-threshold triggers looked up at catalog arrival times beat a high-threshold daily list. But the pick trigger was chosen on other stations (it could have been fixed before deployment), the start policy turned out second-order (X117b), and no query-time configuration change is involved. My own check (exploratory, `results/X117b_events.csv.gz` -> `results/X117_events.csv.gz`): a *streaming* D2p(Tb=128, Ts=2048), k=6.5 chosen on the four 2014-15 stations and applied unchanged to the 2012-13 stations picks 0.911 of the 45 visible earthquakes (event-weighted; station mean 0.942), as well as or better than the held-out query triggers (0.84-0.93). So a node that logged a fixed low-threshold candidate list in flash at write time and answered catalog lookups from it would match X117 with no re-triggering, no S5 and no schedule. A referee will say that the first contribution bullet is real but is "archive plus catalog lookup" (PRESTO-style pull from the archive), while the novel parts (query-time θ, start policy, fixed-start schedule) are supported only by X113 (registered overall not supported) and by a consistency effect of about 1 % of coincidence triggers with no recall change.

---

## 3. Major concerns (ranked)

### M1. The X117 gain is not attributable to query-time re-triggering; a write-time candidate log is the missing baseline
- **Evidence.** (a) In X117 the pick trigger is chosen on the other three stations (`host/exp2/x117.py`, `run()`/held-out loop); nothing about it needs the query. (b) X117b: the three starts are within 0.04 event-weighted, and on station means the fixed-start warm-up is *below* page-local (0.839 vs 0.865); the paper itself concludes "the start policy is a second-order choice" for picks (l.225). (c) Post-hoc check above: a stream trigger fixed on the other deployment year gives 0.911 (D2p) and 0.889 (R2w, k=4.75) on X117 data. (d) The paper's own query taxonomy (l.83) separates "interval queries" (short interval from external information) from "re-queries" (archive re-scanned with a changed θ). X117 is an interval query, but the subsection, abstract and first bullet call it "re-querying".
- **Fix (experiment, one hour on existing files; register first).** Add two baselines to the X117 table: (i) *write-time candidate log*: stream trigger with (struct, k) fixed on SM16 stations, candidates stored in flash, answer = first stored candidate in the catalog window; (ii) *daily top-9*: the stream trigger's nine highest-scoring candidates per day (what a buoy with an hourly or daily cap does, cf. Baumgartner). Then state plainly what part of the gain needs re-triggering. If (i) matches X117, as my check suggests, reframe the first contribution as "keeping and querying the archive within the SBD share" and move the case for query-time θ to a test where θ must change: a second user (whale band on the HARP data, or a new band or event type on the OBS data) re-scanning the archive at the SBD share, against θ0 and against the write-time log of the first user's θ.
- **Text fix.** Rename the subsection "Catalog-targeted interval queries within an SBD share", and say in the abstract that the pick configuration could have been fixed in advance.
- **Effect.** Without it, a knowledgeable referee will see a disconnect between headline and contribution (reject +0.05). With an honest reframing and a cross-θ SBD test (supported or not), reject -0.07, minor +0.05.

### M2. The headline comparison mixes event-weighted query recall with station-mean θ0 recall
- **Evidence.** Abstract, l.53, l.198 and l.225 put the queries' event-weighted 0.84-0.93 (X117) and 0.83-0.87 (X117b) next to θ0's *station mean* 0.36 and 0.34. Event-weighted θ0 is 13/45 = 0.29 (X117) and 25/83 = 0.30 (X117b) (`results/X117_events.csv.gz`, `results/X117b_events.csv.gz`, rows D2p(Tb=512,Ts=512) k=26.5, column `daily`). Station means for the queries are 0.69/0.95/0.95 (X117) and 0.87/0.84/0.89 (X117b). The result file's own reading says "0.36 (16/45 ...)", but the station counts are 3+1+5+4 = 13. The gap is larger than reported, but the units must match.
- **Fix (text).** Use one weighting throughout (event-weighted, with station means in parentheses): "0.84-0.93 vs 0.29 (registered); 0.83-0.87 vs 0.30 (replication, θ0 in-sample)". Add the analogue of "10 of 213": the queries recovered 26 of the 33 visible earthquakes θ0 missed (X117), and 47 of 58 (X117b); θ0 found 1 and 3 that the query missed.
- **Effect.** Credibility; reject -0.02 if fixed. Left as is, it is the first number a referee recomputes.

### M3. Is the θ0 comparison fair? Mostly yes, but θ0 underspends its share, and the precision of the answers is not reported
- **What is fair.** θ0 was fixed on other stations (SM16, 2014-15) before the X117 data were scored (rule bd083df 11:46:19, θ0 c33d6f0 11:49:56, result 8d6de89 13:24:15). Queries come from the catalog alone (Mq from catalog counts only). The k extension to 30 (CHANGELOG 12:05, commit 96f6d40 11:47:41) was made before any result, applies to θ0 and queries alike, and was needed because the saved k <= 6 grid had no stream setting at <= 9/day. Scoring favours θ0: θ0 counts *any* trigger in the event window (`anyin`), while a query hit requires the *first* trigger in +-60 s to fall in it. On X117b, θ0 is in-sample and favoured. The truth window is [tp - 3 s, ts + 10 s] (`sm16.py` l.108-109), and non-visible queried events got an answer in their event window only 0.14 (X117) and 0.12 (X117b) of the time, so query hits are well above chance.
- **What is not shown.** (a) θ0 spent 0.4-1.7 candidates/day on X116b, 1.0 on average: 5-20 % of the nine-entry share. A single k fixed so that the *worst* SM16 station fits nine is a weak operational baseline; a daily top-9 or per-station k would use the share. My in-sample oracle (best D2p setting with <= 9/day per station; `results/X117_theta0_sm16_curves.csv.gz`) on SM16 gives 0.25/0.40/1.00/0.44 (event-weighted 0.39), and on X116b reaches 1.0 on FS01B and FS20B where θ0 had 0.71 and 0.33. The gain survives (0.39 vs 0.83-0.87), but it shrinks by about a quarter to a third. (b) The user receives answers to all 284 queried events, not only the 45 visible ones. With the chosen page-local triggers, 134 answers were sent and 38 were correct (precision 0.28; X117). In X117b, 69 of 120 (0.58). The user cannot tell which are correct. "Recovers in eight bytes what the fixed trigger had discarded" (l.225) needs this caveat, and the 8-byte entry should carry a score so that the user can rank. (c) Uplink: each query is an SBD mobile-terminated message (3.4 queries/day/station on average); the share counts only the downlink. (d) "At most nine a day per station" (l.225) is an average over the window (`x117.py`: count/days), not a daily cap.
- **Fix (experiment + text).** Add the top-9 and per-station-oracle θ0 rows (exploratory, labelled). Report answers sent, correct answers, precision and uplink messages. Reword "at most nine a day" to "on average".
- **Effect.** reject -0.03 if done; otherwise referees will ask.

### M4. The registered verdicts are reported honestly in the body, less so in the abstract, table and conclusion
- **Honest.** l.225 states T1a (0.69 vs 0.90) and T2 (-0.27) not supported, T1b supported, and that X117b's predictions (U1-U3) all failed ("neither held"). ARGUMENT 44's principle is retracted and no start rule is claimed. This is good practice.
- **Not honest enough.** (a) Abstract: "(registered)" is attached to 0.84-0.93 vs 0.36 without "overall not supported", and 0.93 is the *streaming* start, which reads the whole log from the start. (b) Table II l.198 gives no verdict, unlike the X113 row. (c) "starts within 0.04" (l.198, l.225) is the event-weighted spread (0.036); on the registered metric (station mean), GLs - D2p = -0.050 (U1 not supported) and the range is 0.839-0.889. (d) The conclusion (l.269) does not mention the re-query result at all, although it is the first contribution bullet.
- **Fix (text).** Abstract: "registered gain supported (+0.33); predicted page-local accuracy not supported". Table: add verdicts. Use the station-mean spread for U1. Add one sentence to the conclusion.
- **Effect.** reject -0.02.

### M5. Novelty versus the new related work
- The related-work paragraph is accurate and helpful, but it cuts against the novelty sentence. VoxNet runs newly installed detectors over raw audio saved in node flash, "motivated by re-analysing recent data with new detectors". PRESTO pulls archived values from the sensor on demand. The remaining distinctions (the answer is bounded to a link share; a recursive detector's page answer depends on where reading starts) are exactly the parts X117/X117b show to be second-order for the main IoT use. l.63 "None of these telemetry-poor systems re-runs a trigger ..." is true only because VoxNet and PRESTO are excluded from "telemetry-poor"; say that explicitly. The Baumgartner buoy is the strongest motivation in the paper (two thirds of the missed right-whale detections came after the hourly cap). Use it as the operational baseline (cap = daily top-K; M3 fix (a)) rather than only as a citation.
- **Fix (text).** One sentence stating the novelty as (i) the S5 requirement and fixed-start schedule for recursive detectors on read paths and (ii) the SBD-share evaluation on C1 data, not "re-running triggers over the archive" per se.
- **Effect.** reject -0.02 against referees from the sensor-network storage community.

### M6. Carried over from A5 and still open
- Proposition P is still a "Proposition" with no proof, and its three registered predictors failed (now disclosed, l.111). Either demote it to a design rule or compute rho_E per page on X116b/HARP (A5 M4). "The two ends of our slot schedule" (l.69) is unchanged.
- No data figure: an IoT-J referee expects at least recall-vs-bytes curves for the OBS stations and a bar chart for X117/X117b.
- Bootstrap or event-level confidence intervals for the X116b ratio and X117 gains are still missing (n = 4 stations, FS20B 3 events).
- **Effect.** About +-0.05 between major and reject, as in A5.

---

## 4. Numeric and labeling errors (manuscript vs file)

| # | Location | Manuscript | File (path: value) | Verdict |
|---|---|---|---|---|
| 1 | Abstract l.34; l.53; l.198; l.225 | queries 0.84-0.93 (event-weighted) "against 0.36"; 0.83-0.87 "against 0.34" | `results/X117_events.csv.gz`: θ0 event-weighted 13/45 = 0.289; `results/X117b_events.csv.gz`: 25/83 = 0.301; 0.362/0.344 are station means (`X117_targeted_requery.md`, `X117b_targeted_requery.md`) | **Mixed weighting** |
| 2 | l.225 | θ0 "0.2-1.7 candidates a day" | `results/X117_targeted_requery.md`: 1.5, 0.4, 0.4, 1.7 (CHANGELOG 13:21: "0.4-1.7") | **Wrong** (0.4-1.7) |
| 3 | Table II l.198 | "<= 6 entries/day" | `results/X117b_targeted_requery.md`: R2w 3.4, 1.6, 5.9, **6.3** | **Wrong** (<= 6.3, or "1-6") |
| 4 | l.198; l.225 | "starts within 0.04" | `results/X117b_targeted_requery.md`: event-weighted 0.831-0.867 (0.036); station mean 0.839-0.889, U1 GLs - D2p = **-0.050** | **Understated on the registered metric** |
| 5 | Abstract l.34; Table II l.198 | "(registered)" / "(registered; replication)" with no verdict | X117 Overall **not supported** (T1a, T2 failed); X117b Overall **not supported** (U1-U3) | **Verdict omitted** |
| 6 | Section title l.220; abstract; l.53 | "re-querying" | l.83's own definition: a catalog-targeted short interval is an *interval query*; no θ change is involved | **Mislabelled** |
| 7 | l.225 | queries "at most nine a day per station" | `host/exp2/x117.py`: Mq chosen so that count/days <= 9 (average rate) | **Imprecise** (average, not cap) |
| 8 | l.223 | raw window "about 18 KB per earthquake" | +-60 s x 50 Hz x 2 B = 12 KB; four 4-KB pages = 16 KB | **Not derivable**; state the basis |
| 9 | Abstract l.34 | page-local "within 0.03 of its recall" (per-station bytes in the same clause) | `results/X116b_obs_confirm.md`: mean -0.024; per station -0.01, **-0.12** (FS20B), 0.00, +0.03 | **Mean presented beside per-station range**; say "mean" |
| 10 | Abstract l.34 | X117b θ0 "against 0.34" | `X117b_targeted_requery.md`: "theta0 here was chosen on these SM16 stations (in-sample): report only" | **Disclosure missing in abstract** (in body l.225) |
| 11 | Conclusion l.269 | no mention of the re-query result | first contribution bullet l.53 | **Inconsistent** |
| 12 | `results/X117_targeted_requery.md` Reading | "theta0 daily list 0.36 (16/45 by station mean ...)" | station counts 3 + 1 + 5 + 4 = **13**/45; commit 8d6de89 message "0.36 -> 0.93 event-weighted" | **Wrong in result file and commit message** |
| 13 | `SPEC/experiments.md` l.1174, l.1189; ARGUMENT 43/44 headers | X117 "11:55"; X117b "13:35"; ARGUMENT 44 "13:35" | git: X117 rule bd083df 11:46:19 (θ0 computed 11:49:56); X117b rule in 8d6de89 13:24:15, X117b result 7a91860 **13:30:54** | **Registry header later than the result** (order by git is correct; same class as A5 #15) |
| 14 | Table II l.205 (A5 #10) | schedule vs deep without verdict | `results/X111b_network_truth.md`: E3 **not supported** | **Open** |
| 15 | Table II l.186 (A5 #8) | "HARP, 8 new files, 39 events" | ratio from 4 files with >= 3 truth (35 events) | **Open** |
| 16 | l.238 (A5 #9) | "two of the three new units ... the third ... and the one unit that met" | four units | **Open** |
| 17 | l.104 (A5 #11) | sketch pays off above "about 0.2" queries per written page | condition (ASIC write path, typical NAND) omitted | **Open** |
| 18 | l.164 (A5 #12) | "1.58 mm^2 of placed cells and 4 KB buffer macro"; "no routing violations" | design area incl. macro; X103 G1 PDN short at macro, not signoff | **Open** |
| 19 | l.91 vs l.253 (A5 #13) | full-day scan "0.2-1.2 %" | l.253: flash 0.17-0.53 % *plus* 0.2 % (datapath) or 1.2 % (firmware) | **Open, inconsistent** |
| 20 | Table I l.154 (A5 M6) | finite window: "more bytes at equal recall" | l.248: 0.85-1.02x on C1 data | **Open, contradicted by the text** |

Checked and correct: X117 45 queried truth events, 4 stations, T1b +0.326 (+0.33), R2w station mean 0.688 (0.69), T2 -0.267, event-weighted 38/45 = 0.84 and 42/45 = 0.93, entries 1.2-2.6/day, 7 page-local misses of which 6 answered before the window, two about 4 s early, k = 26.5, 2014-15 θ0 selection; X117b 83 events, event-weighted 0.83-0.87; X116b 0.002-0.12 % (median 0.039 %), per-station 0.82/1.07/1.02/0.35, 1-40/day; X111b 0.62-1.66 % (0.91 %), +0.003 to +0.010, 1.2-2.5 % (2.1 %); X113 0.060/0.141, 1.20; X114 66-1,262, 1,500-17,000, 26,000-109,000, 0.5-870 KB/day; SBD share 72 B = 9 entries.

**Count: 20 items. New in the X117/X117b material: 13 (#1-#13), of which 10 are in the manuscript (#1-#11 minus #9, which was partly flagged in A5 M2): 2 wrong values (#2, #3), 1 mixed weighting (#1), 3 omitted verdicts or disclosures (#5, #10, #11), 2 mislabelled or imprecise terms (#6, #7), 1 understatement (#4), 1 non-derivable number (#8); 2 outside the manuscript (#12, #13). Carried over from A5 and still open: 7 (#14-#20).**

---

## 5. Status of each A5 major point

| A5 point | Status | Note |
|---|---|---|
| M1: gain of re-triggering over the deployed trigger not measured | **Partly resolved** | X117 (registered) and X117b measure a gain of catalog-targeted queries over a pre-deployment daily list at the SBD share: large, robust and above chance. It is not a re-query with a new θ, and a write-time candidate log with a fixed θ would likely match it (M1 here). The "10 of 213" analogue (26 of 33) is computable but not reported |
| M2: OBS geometric mean hides one station | **Resolved in text** | Per-station 0.82/1.07/1.02/0.35 and "set by FS05B" (l.230); abstract gives 0.35-1.07. Bootstrap not done; "within 0.03" in the abstract is a mean (error #9) |
| M3: OBS chain disclosures | **Resolved** | Extension after the X116 numbers and E1 = 10x smoke value disclosed (l.230); SM16/X116/X116b headers corrected. The same header problem recurs for X117/X117b (error #13) |
| M4: technical depth of propositions | **Partly** | Prop. A wording fixed ("multiplied by at most"); X75 failed predictors disclosed and P declared qualitative (l.111). P is still labelled a proposition; rho_E not computed; "two ends" kept (l.69) |
| M5: S2 framing, X115 verdicts | **Resolved** | "one of four stations fits ... nine" (l.230); X115 B1/B2 registered verdicts and the post-hoc "not evidence" reading stated (l.218) |
| M6: presentation | **Partly** | Cascadia 7D in data statement with citation (done); self-contradictory abstract clause removed (done). Open: no data figure, Table I finite-window cell, 74 J unsourced, Q.16 undefined, stale header comment l.3-4, PDN short (error #18) |
| A5 errors #1-#17 | 9 fixed (#1, #2, #3, #4, #5, #6, #7, #14, #15); 6 open (#8-#13 -> here #14-#19); #16-#17 traceability not checked further | see Section 4 |

---

## 6. Length and venue fit

At 8 pages the paper is short for an IoT-J regular paper (typically 10-14), and it reads as a compressed conference paper: most evidence is in one-line clauses and one dense table, there is no data figure, and the system is not modelled. What to add (roughly 3-4 pages):

1. **System model section (1 page).** A link model: SBD MO/MT message sizes and cost, uplink for queries, contact schedule, and the 20 % share derived rather than asserted. An energy model with sources for 74 J/day (battery capacity, deployment length), flash read/program energy and MCU cycles. A formal query and answer format: what the 8-byte entry encodes (time, page, score), how θ is encoded on the uplink and its size.
2. **Figures (1-1.5 pages).** (a) Recall vs candidates/day for the four OBS stations, streaming vs page-local vs warm-up, with the SBD and dial-up shares marked. (b) X117/X117b bar chart: θ0 (fixed, top-9, per-station oracle), write-time candidate log, query starts, per station with event counts. (c) Fraction of coincidence triggers changed vs L for continuous warm-up and schedule (X111/X111b). (d) Optionally, a timeline of one station-week showing θ0 entries, catalog events and query picks.
3. **Stronger baselines (0.5 page).** Daily top-K (the operational cap used by Baumgartner-type buoys), write-time candidate log with fixed θ, and a stateless (non-recursive) re-run as VoxNet would do it (finite window, partly in X109).
4. **A cross-θ SBD experiment (0.5 page).** The test that only query-time θ can pass: a second user's band or event type on the same archive within the SBD share (M1).
5. **An end-to-end scenario (0.5 page).** A simulated deployment year: weekly surfacing, a catalog stream, a query policy and link cost, giving earthquakes recovered per dollar of Iridium vs raw-window requests (18 KB each; error #8). This is the IoT-J-shaped result that the current paper lacks.
6. **Firmware implementation numbers.** The datapath has no energy advantage (l.165), so give the MCU firmware path as the primary implementation (cycles/page, code size, RAM for m slots), with the FPGA as a bit-exact reference.

With items 1-3 and 5 the paper reaches about 11-12 pages, and venue fit improves from "storage/SP technique paper with an IoT framing" to an IoT systems paper.
