# Slide spec: final talk v2, 10 minutes (NQE402-Final style)

`spec.py`에서 생성 (`python3 slides/final_v2/make_placeholders.py`). 규칙: `PPT_SPEC.md`. 덱: `final_v2_placeholders.pdf`. 모든 핵심 메시지는 합의 전까지 초안이다.

**표지:** PACT: One Answer per Page, from the Fewest Flash Reads — Re-running a MERMAID float's triggers over its flash log

**약어 줄:** Page-aligned starts · Answers repeat · Certified fewest reads · Triggers in hardware

**Punchline:** Start each page's warm-up at a fixed page: one answer per page, from the fewest reads.

**시간:** 본편 19장, 9분 40초.

## 1. 흐름과 담당 (초안, proposal과 같은 방식)

문제 정의 · 시스템 정의 · 선행연구 (LJH) → 펀치라인과 설계 (HJJ) → 평가 (LJH) 세 구간이다 (HJJ 12/5, proposal과 같은 방식). 담당 표시 (영어, 예: `S06 · HJJ · 0:45`)는 slide 오른쪽 아래에 있고 제출 전에 지운다. 작업 규칙 (자기 slide만 고친다, pptx는 한 번에 한 사람, 핵심 메시지 `초안` → `합의 (날짜)`)은 `slides/proposal/README.md` 2절을 따른다.

```
 S01 Title
 S03 A Float Keeps What It Cannot Send --> S05 PACT: The System in Two Stages --> S15 Prior Work: Two Stages in the Field --> S04 What a Re-run Must Do --> S18 What Prior Work Covers   LJH  2:55
 S19 Background: Where a Trigger Starts --> S20 Background: Two Prior Fixes --> S06 Observation: The Start Matters --> S02 Our Answer --> S07 Warm Up from a Fixed Page --> S08 Fewest Reads --> S09 ③ Datapath on the Read Path --> S21 ③ Datapath: Slots Keep the Runs   HJJ  4:05
 S10 Board: Bit for Bit --> S11 Same Events as Streaming --> S12 One Answer per Page --> S13 What It Buys a Float --> S14 Conclusion   LJH  2:20
 B0 Backup --> B1 .. B17 --> R References
```

| 구간 | 담당 | slide | 시간 |
|---|---|---|---|
| Problem, system and prior work | LJH | S03, S05, S15, S04, S18 | 2:55 |
| Background, observation, gap, punchline and design | HJJ | S19, S20, S06, S02, S07, S08, S09, S21 | 4:05 |
| Evaluation | LJH | S10, S11, S12, S13, S14 | 2:20 |

- 발표자별 합계: LJH 5:15, HJJ 4:05 (S01 표지 0:20은 Joint)
- 순서 근거: 요구 다섯 (S04) → 선행연구가 덮은 것 (S18) → 관찰 (S06) → HJJ가 S02 Our Answer로 남은 두 요구 (④ ⑤)를 닫는 펀치라인을 말한다 (12/5: S17은 S02에 합침). 설계는 S07 (P) → S08 (C) → S09 · S21 (T, datapath와 slot 동작). 평가는 board → streaming과 같은 event → 이어 붙인 답 → 무엇을 얻나 → 결론 순서
- 메시지 일관성: S02의 펀치라인과 S14의 결론은 같은 문장이다. ID는 바꾸지 않았으므로 쪽 순서와 ID 순서가 다르다
- backup 담당 (답하는 사람): HJJ B1, B2, B3, B12, B13, B20, B21; LJH B4, B5, B6, B7, B8, B9, B10, B11, B14, B15, B18, B19. B0 · Key numbers · R은 Joint

## 2. 본 발표 slide

| 쪽 | ID | 담당 | 제목 · 핵심 메시지 | 보여줄 것 | 근거 줄 | 숫자 출처 | 위치 | 시간 |
|---|---|---|---|---|---|---|---|---|
| 1 | S01 | Joint | **PACT: One Answer per Page, from the Fewest Flash Reads** | 제목, 부제, 약어 줄, 이름, 날짜 | | | | 20 s |
| 2 | S03 | LJH | **A Float Keeps What It Cannot Send** · A float sent 10 of the 213 earthquakes it recorded; the rest stayed in flash. | left: application picture; right: service table (signals, users, service level, use, data) | The satellite link carries a few hundred bytes per surfacing: an event list fits, raw data does not. | pipat2022 (10 of 213); EarthScope-Oceans, OOS2025-378 abstract ('Around 100 MERMAIDS have been deployed so far, and many have been operating continuously for over six years'); EarthScope FDSN station service, network MH (doi:10.7914/SN/MH): 19 floats archived 12/5, open end times, first 2018-06-26, one added 2025; service levels: S04; picture: make_illustration.py |  | 40 s |
| 3 | S05 | LJH | **PACT: The System in Two Stages** · Stage 1 on the float is general; stage 2 on shore does the detail. | system diagram with numbered parts. Float: (1) hydrophone -> (2) flash log -> (3) read-path datapath, (4) firmware = stage 1, one general trigger re-run with settings chosen at query time; (5) satellite link; (6) shore = stage 2: classify, match floats, pick arrival times | One query: an interval and a trigger setting. One answer: the event list. | paper Fig. 1 (figs/fig_system.pdf); ARGUMENT 22, 32, 83 |  | 40 s |
| 4 | S15 | LJH | **Prior Work: Two Stages in the Field** · Deployed systems split the work: detect on the node, decide on shore. | table: system / stage 1 on the node / stage 2 on shore | Stage 1 settings can be tuned by satellite, but its algorithm is fixed before deployment. | Sukhovich 2015 p.4 ('Each detected signal is then analysed by a dedicated discrimination algorithm'; 'we are unable to reprogram at distance the discrimination algorithm ... two-way communication via Iridium allows us to manipulate digital filters and adapt acceptance parameters'); Simon 2022 p.14 ('Every single MERMAID seismogram discussed here was reviewed by a human'); Baumgartner 2019 p.2 (detections sent every 2 h over Iridium, 'reviewed once a day by an analyst'); Werner-Allen 2006 p.4 (Fetch: 'The node reads the requested block from flash'). PDFs: tmp/me/paper/refs/deploy, systems |  | 30 s |
| 5 | S04 | LJH | **What a Re-run Must Do** · A re-run of stage 1 must do five things; three are service levels. | five numbered sentences, one per line; service level at the right | Energy does not bind: a full-day scan costs at most about 2 % of a 74 J daily budget. | paper System and Service Levels (S1, S2, R; energy 2 % of 74 J); ARGUMENT 25, 31, 84; Prop. opt (reads) |  | 30 s |
| 6 | S18 | LJH | **What Prior Work Covers** · Prior work covers the first three needs; the last two stay open. | the same five sentences, each with its prior work in small type below; covered ones grey, open ones navy | A recursive trigger keeps state across pages, and split recursions run on servers. | see B8 (matrix with the source of every cell); paper Related Work; PDFs in tmp/me/paper/refs |  | 35 s |
| 7 | S19 | HJJ | **Background: Where a Trigger Starts** · A recursive trigger remembers the past, so where it starts matters. | real sea-floor pressure record with an M3.1 earthquake; STA/LTA warmed up from 09:00 (one event, the quake) vs started cold at 180 s (a false event at once). Below: the two prior fixes. | Started cold, the trigger fires before the quake; warmed up, it fires on the quake. | host/realdata/obsP_obs_gorda/GB220_HDH_20140221.mseed; USGS ComCat nc72172021 (M3.08, 09:03:02 UTC); figure: make_hjj_figs.py s19 (cold run crosses k at 183.7 s, warm run first at 211.6 s); Belletti 2015; Nehab 2011 |  | 30 s |
| 8 | S20 | HJJ | **Background: Two Prior Fixes** · Prior fixes split one long run; a float's queries don't line up with it. | three rows of numbered pages, each with a caption: warm-up blocks (Belletti 2015), carried state (Nehab 2011), a float's short overlapping queries | So which page should each query warm up from? That choice is what we fix. | paper Related Work; Belletti 2015 (overlapping blocks with padding); Nehab 2011 (exact carries between blocks); figure: make_hjj_figs.py s20 (schematic) |  | 35 s |
| 9 | S06 | HJJ | **Observation: The Start Matters** · Observed: the start changes answers, and restarting costs reads. | two observation sentences, each with its measurement in small type below | 7.9 % of days differ; restarting at midnight reads 124× the pages. | results/X149_consistency.md (B CW 0.079, 33 of 420); results/X150_board_pressure.md (P5: median over all 276 lookups, 230 on the board + 46 reference-only, = 124; per-deployment median reads 6~11); figure: make_hjj_figs.py |  | 35 s |
| 10 | S02 | HJJ | **Our Answer** · Fix where each page's warm-up starts: one answer per page, fewest reads. | left: three stacked boxes joined by down arrows (fix each page's start -> one answer per page in every query -> the fewest reads, proved, and a datapath runs it); right: reads per query vs query length, fixed start against restart at midnight | Board: 460 of 460 requests bit-exact; median 6~11 pages read, 1/124 of restarting at midnight. | results/X150_board_pressure.md; figure: make_hjj_figs.py (all 276 lookups) |  | 30 s |
| 11 | S07 | HJJ | **Warm Up from a Fixed Page** · Each page k warms up from a fixed page c(k), the same in every query. | schedule c(k): page axis; two queries of different extent share the start page of every page; warm-up L pages, start step s |  | paper Sec. schedule; figs/fig_schedule.pdf |  | 30 s |
| 12 | S08 | HJJ | **Fewest Reads** · A query reads its pages, one warm-up and one start step; none reads fewer. | left: the bound (xelatex image) and a bar of the three kinds of pages one query reads; right: bar chart, pages read vs saved states m (one state re-warms every page; two reach the bound) | One saved state re-warms every page (256 reads); two reach 69; more add only logic. | paper Prop. opt; results/X85_slots_pareto.md; figure: make_hjj_figs.py s08_slots |  | 30 s |
| 13 | S09 | HJJ | **③ Datapath on the Read Path** · A datapath beside the flash runs the trigger; firmware sets each start. | datapath diagram: page buffer -> statistics passes -> filter -> state slots -> events; firmware sets the start page of each page | 142 µs per page read on the board, page open and firmware included. | paper Fig. datapath and caption; paper Section board test (median 142 us per page read incl. emulated page open and firmware; = median (t_dev - t_tx)/reads over 230 board rows of results/X150_rows.jsonl / 50 MHz); X85 | ③ | 30 s |
| 14 | S21 | HJJ | **③ Datapath: Slots Keep the Runs** · Each slot keeps one run across pages; firmware loads it only when a run starts. | left: state slot vs page (L 4, s 2, m 3): warming up, answering, load marks; right: implementation table | Three slots add 7 % cycles per page; a slot per warm-up page (L + 1) would make it 2~4× larger. | paper Implementation (5,528 LUT, 3,832 FF at 50 MHz; 284 of 284 runs; 6,506 vs 6,079 cycles per page, L = 2 on three slots; sky130 1.58 mm2 at 50 MHz) and Design (430~740 LUT per slot; m = L + 1 about two to four times larger); results/X85_slots_pareto.md; Prop. query-shape proof (slot (c/s) mod m); figure: make_hjj_figs.py s21_slots |  | 25 s |
| 15 | S10 | LJH | **Board: Bit for Bit** · On sea-floor pressure data, the board matched the PC model bit for bit. | left: board photo (Artix-7 + flash); right: table, stations / lookups / requests / bit-exact / reads | 460 requests, all bit-exact; median 6~11 pages, within the bound. | results/X150_board_pressure.md |  | 35 s |
| 16 | S11 | LJH | **Same Events as Streaming** · On pressure sensors and hydrophones, the fixed start finds the streaming events. | dots: agreement J per deployment (median, whisker to the lowest setting), ε 0.005 and 0.05; moored hydrophones NRS02 / NRS04 over 84 days at ε 0.005; right: distant earthquakes, same pick | At ε 0.005, median agreement 0.9992~1.0000 on all four deployments and both hydrophones. | results/X151_pressure_j_tele.md (A1, A2, B1, B2 supported; 20 channels = 4+4+4+8; P: M >= 5, 30~95 deg); results/X153_nrs.md + results/X154_nrs_long.md (NRS02/NRS04, 4 x 21 days, 1,498 of 1,498 picks same); figure: make_hjj_figs.py s11 |  | 30 s |
| 17 | S12 | LJH | **One Answer per Page** · Answers joined after a lost message match only with the fixed start. | bars: station-days whose stitched list differs, continuous warm-up 7.9 % vs fixed start 0 %; inset: picks equal the streaming picks 27 of 27 | Warm-up from the request's start: 33 of 420 days differ. Fixed start: 0 of 420. | results/X149_consistency.md |  | 30 s |
| 18 | S13 | LJH | **What It Buys a Float** · Reads are known before each query; a full-day scan costs at most 2 % of energy. | three rows: reads known before a query runs (the bound, S08); a full-day scan at most about 2 % of the 74 J daily budget; no query state on the float, a lost message is re-asked by page (S12) | A lookup reads a median 6~11 pages; even a full-day scan uses at most about 2 % of a 74 J day. | paper Cost section; paper Prop. opt |  | 25 s |
| 19 | S14 | LJH | **Conclusion** · Start each page's warm-up at a fixed page: one answer per page, fewest reads. | chain of four boxes: a float keeps what it cannot send -> fix the start -> fewest reads (proved) -> bit-exact on the board; open items under it |  |  |  | 20 s |

## 3. Backup

| ID | 담당 | 묶음 | 제목 (질문) | 한 줄 답 | 근거 | 출처 | 위치 |
|---|---|---|---|---|---|---|---|
| B1 | HJJ | Method | Backup 1: Why not start each page from itself? | A recursive trigger then loses its warm-up and its events. | page-local start vs fixed start on pressure channels | results/X148_pressure.md; paper Lemma |  |
| B2 | HJJ | Method | Backup 2: Why not a longer continuous warm-up? | Overlapping requests then disagree on 7.9 % of station-days. | stitched-list differences, continuous vs fixed start | results/X149_consistency.md |  |
| B3 | HJJ | Method | Backup 3: Why not store every setting's state? | A checkpoint grid costs 48 B per page for each setting. | checkpoint storage vs settings | results/X143_checkpoint_model.md |  |
| B4 | LJH | Method | Backup 4: How is ε chosen? Is 0.99 significant? | ε is fixed by rule; at 0.005 every lower bound is at least 0.9992. | station-bootstrap intervals of J | results/X144_disjoint_eps.md; results/X145_j_ci.md |  |
| B5 | LJH | Evidence | Backup 5: What about the vertical seismometers? | They are a proxy; the float records pressure. | J on 20 vertical channels | results/X135 (verify file) |  |
| B6 | LJH | Evidence | Backup 6: Does re-running raise recall? | Keeping the record raises recall; the schedule keeps answers exact. | recall with and without the record | results/X132; results/X141_writetime_log.md |  |
| B7 | LJH | Evidence | Backup 7: Were the tests chosen after the fact? | Each rule was committed before its run. | ledger: rule commit time vs result time | supplement ledger |  |
| B8 | LJH | Prior work | Backup 8: How does each prior scheme compare? | Each line of work meets some needs; ④ with ⑤ for a recursion is left. | table: pane / overlap-save / PRESTO vs this work | paper Related Work |  |
| B9 | LJH | Evidence | Backup 9: How much energy does a lookup cost? | (verify) a lookup reads a few pages; reads are a small share. | energy per lookup vs daily budget | paper Cost section; results/X150_board_pressure.md |  |
| B10 | LJH | Parts | Backup 10: ① Hydrophone: what is recorded? | One hydrophone at about 40 Hz. | sensor, rate, page size | paper System | ① |
| B19 | LJH | Evidence | Backup 19: What does stage 1 target, on what data? | Earthquakes and calls below 20 Hz, on 20 pressure channels. | table signal / why users want it / test data: teleseismic P and T-phase (tomography picks); local earthquakes (catalogs); fin and blue whale calls below 20 Hz (presence). Test data: pressure channels of 20 ocean-bottom stations (hydrophone / DPG, 40~125 Hz), Cascadia 7D, Alaska XO, Gorda Z5, Blanco X9; truth: USGS ComCat | EarthScope FDSN 7D, XO, Z5, X9 · USGS ComCat |  |
| B20 | HJJ | Evidence | Backup 20: What is measured, and what modelled? | Answers and reads are measured; energy and the link are modelled. | table | paper Table 'What is measured' |  |
| B21 | HJJ | Prior work | Backup 21: How do we differ from split recursions? | Prior splits fix the start per run or carry state; we fix it per page, for every query. | table | paper Related Work; Belletti 2015; Nehab 2011; Li 2005; Koo 2017; Gu 2016 |  |
| B18 | LJH | Parts | Backup 18: ① What else does a float hear? | Every sound below 20 Hz: quakes, eruptions, whales, ocean noise. | table signal / who uses it / source: teleseismic P and PKP (mantle tomography; Simon 2022, Nolet 2019); T-phases and local earthquakes (catalogs; Pipatprathanporn 2022); volcanic eruptions (Hunga Tonga 2022 recorded network-wide; EarthScope-Oceans 2025); fin and blue whale calls below 20 Hz (presence); ocean ambient noise and microseisms (Sukhovich 2015, Pipatprathanporn 2022). Out of band: sperm whale clicks (kHz) | Pipat. 2022 · Simon 2022 · Nolet 2019 · ESO 2025 |  |
| B11 | LJH | Parts | Backup 11: ② Flash log: how are pages laid out? | Fixed-size pages in time order. | page layout | paper System; host/isp/defs.py | ② |
| B12 | HJJ | Parts | Backup 12: ③ Datapath: what is inside? | Page buffer, statistics, filter and state slots. | block diagram + LUT / FF table | results/X85_slots_pareto.md | ③ |
| B13 | HJJ | Parts | Backup 13: ④ Firmware: what does it do? | It steps the start pages and reads the events. | firmware loop | paper Implementation | ④ |
| B14 | LJH | Parts | Backup 14: ⑤ Link: what fits in a message? | An event list fits; raw data does not. | answer sizes vs message size | paper Table 'Answer sizes' | ⑤ |
| B15 | LJH | Parts | Backup 15: ⑥ Shore query: what does it carry? | A stream, an interval and a trigger setting. | query fields | paper Protocol | ⑥ |
| B16 | Joint | Key numbers | Problem and method (1/2) | (표: what / value / slide, 쪽 번호 링크) | | | |
| B17 | Joint | Key numbers | Evidence and hardware (2/2) | (표: what / value / slide, 쪽 번호 링크) | | | |

## 4. Key numbers (각 숫자 → 보여주는 쪽)

- **B16 Problem and method (1/2):** Float = 10 of 213 earthquakes sent (<2>); Service level = recall 0.95 at most 1.05× streaming bytes; 20 % of the link (<5>); Energy = full-day scan: at most about 2 % of 74 J (<5>); Link = a few hundred bytes per surfacing (<2>); Schedule = each page starts at a fixed earlier page (<11>); Warm-up = set by the slowest time constant and ε (<11>); Reads = pages asked, one warm-up, one step; none fewer (<12>); Slot cost = 430~740 LUT, about 135 FF per slot (<12>)
- **B17 Evidence and hardware (2/2):** Board = 460 of 460 requests bit-exact (<15>); Reads = median 6~11 pages; 1/124 of a midnight restart (<10>); Time = 142 µs per page read, all included (<13>); Consistency = stitched lists differ: 7.9 % vs 0 % (<17>); Picks = 27 of 27 equal streaming (<17>); Agreement = median J 0.9992~1.0000 at ε 0.005; 2,687 of 2,689 picks same (<16>)
