# Slide spec: final talk v2, 10 minutes (NQE402-Final style)

`spec.py`에서 생성 (`python3 slides/final_v2/make_placeholders.py`). 규칙: `PPT_SPEC.md`. 덱: `final_v2_placeholders.pdf`. 모든 핵심 메시지는 합의 전까지 초안이다.

**표지:** PACT: One Answer per Page, from the Fewest Flash Reads — Re-running a MERMAID float's triggers over its flash log

**약어 줄:** Page-aligned starts · Answers repeat · Certified fewest reads · Triggers in hardware

**Punchline:** Start each page's warm-up at a fixed page: one answer per page, from the fewest reads.

**시간:** 본편 14장, 9분 10초.

## 1. 흐름과 담당 (초안, proposal과 같은 방식)

proposal처럼 배경 (LJH) → 시스템과 방법 (HJJ) → HW와 결과 (LJH) 세 구간으로 나눈다. 담당 표시 (`S05 · HJJ · 0:45`)는 slide 오른쪽 아래에 있고 제출 전에 지운다. 작업 규칙 (자기 slide만 고친다, pptx는 한 번에 한 사람, 핵심 메시지 `초안` → `합의 (날짜)`)은 `slides/proposal/README.md` 2절을 따른다.

```
 S01 Title
 S02 The Answer First --> S03 A Float Keeps What It Cannot Send --> S04 Two Requirements   LJH  1:55
 S05 PACT: The System --> S06 Why the Start Matters --> S07 Fix the Start --> S08 Fewest Reads --> S11 Same Events as Streaming --> S12 One Answer per Page   HJJ  4:20
 S09 ③ Datapath on the Read Path --> S10 Board: Bit for Bit --> S13 What It Buys a Float --> S14 Conclusion   LJH  2:35
 B0 Backup --> B1 .. B17 --> R References
```

| 구간 | 담당 | slide | 시간 |
|---|---|---|---|
| Background: the answer, the float, two requirements | LJH | S02, S03, S04 | 1:55 |
| System and method: the system, why the start matters, fix it, fewest reads, host evidence | HJJ | S05, S06, S07, S08, S11, S12 | 4:20 |
| Hardware and results: datapath, board, what it buys, conclusion | LJH | S09, S10, S13, S14 | 2:35 |

- 발표자별 합계: LJH 4:30, HJJ 4:20 (S01 표지 0:20은 공동)
- 순서 근거: 배경과 요구 조건 (LJH) → 시스템 · 방법 · host 증거 (HJJ) → datapath · board · 결론 (LJH, HW 담당)
- 메시지 일관성: S02의 펀치라인과 S14의 결론은 같은 문장이다
- backup 담당: B12 LJH, B13 LJH, B9 LJH, 나머지 HJJ. B0 · Key numbers · R은 공동 (정리: HJJ)

## 2. 본 발표 slide

| 쪽 | ID | 담당 | 제목 · 핵심 메시지 | 보여줄 것 | 근거 줄 | 숫자 출처 | 위치 | 시간 |
|---|---|---|---|---|---|---|---|---|
| 1 | S01 | 공동 (정리: HJJ) | **PACT: One Answer per Page, from the Fewest Flash Reads** | 제목, 부제, 약어 줄, 이름, 날짜 | | | | 20 s |
| 2 | S02 | LJH | **The Answer First** · Fix where each page's warm-up starts: one answer per page, fewest reads. | left: three stacked boxes joined by down arrows (a float keeps what it cannot send -> re-running a recursive trigger needs a fixed start -> the fixed start reads the fewest pages, and a datapath runs it); right: reads per query vs query length, fixed start against restart at midnight | Board: 460 of 460 requests bit-exact; median 6~11 pages read, 1/124 of a restart at midnight. | results/X150_board_pressure.md |  | 35 s |
| 3 | S03 | LJH | **A Float Keeps What It Cannot Send** · A float sent 10 of the 213 earthquakes it recorded; the rest stayed in flash. | left: MERMAID float photo or outline (hydrophone, flash, antenna); right: bar 213 recorded vs 10 sent | The satellite link carries a few hundred bytes per surfacing: an event list fits, raw data does not. | pipat2022 (paper Intro); paper Table 'Answer sizes' |  | 45 s |
| 4 | S04 | LJH | **Two Requirements** · Re-running a trigger on the float must meet two requirements. | two numbered rows: 1 One answer per page: a page gives the same events in every query; 2 Fewest reads: no schedule without stored state reads fewer pages. Right column: why (answers arrive in pieces over surfacings; reads and time are bounded on the float) | Pick times feed tomography, so a re-sent page must give the same pick. |  |  | 35 s |
| 5 | S05 | HJJ | **PACT: The System** · The float keeps its record; the shore asks, the float answers with events. | system diagram with numbered parts: (1) hydrophone -> (2) flash log -> (3) read-path datapath, (4) firmware steps the start pages -> (5) satellite link -> (6) shore query (stream, interval, trigger settings) | One query: an interval and a trigger setting. One answer: the event list. | paper Fig. 1 (figs/fig_system.pdf) |  | 45 s |
| 6 | S06 | HJJ | **Why the Start Matters** · A recursive trigger's answer depends on where its run starts. | same page, two queries that start at different pages: the running average differs, so one event appears in one answer and not in the other (illustration) | Two overlapping requests can return different events for the same page. |  |  | 45 s |
| 7 | S07 | HJJ | **Fix the Start** · Each page starts its warm-up at a fixed page, whatever the query. | schedule c(k): page axis; two queries of different extent share the start page of every page; warm-up L pages, start step s | c(k) = s·⌊(k−L)/s⌋, L = ⌈(T_s/P)·ln(1/ε)⌉, s = ⌈L/(m−1)⌉ | paper Sec. schedule; figs/fig_schedule.pdf |  | 45 s |
| 8 | S08 | HJJ | **Fewest Reads** · A q-page query reads at most q + L + s pages, and no schedule reads fewer. | left: the bound as one equation (xelatex image) and its condition (no stored state); right: table, state slots m = 1~4 vs reads and LUT / FF | Each slot adds 430~740 LUT and about 135 FF (Artix-7, 50 MHz). | paper Prop. opt; results/X85_slots_pareto.md | ③ | 45 s |
| 9 | S11 | HJJ | **Same Events as Streaming** · On the float's kind of signal, the fixed start finds the streaming events. | event agreement J per deployment, 20 pressure channels, at ε 0.005 and 0.05 | (pending X151) | results/X151_pressure_j_tele.md (pending) |  | 40 s |
| 10 | S12 | HJJ | **One Answer per Page** · Stitched answers equal one-shot answers only with the fixed start. | bars: station-days whose stitched list differs, continuous warm-up 7.9 % vs fixed start 0 %; inset: picks equal the streaming picks 27 of 27 | Continuous warm-up: 33 of 420 station-days differ. Fixed start: 0 of 420. | results/X149_consistency.md |  | 40 s |
| 11 | S09 | LJH | **③ Datapath on the Read Path** · A datapath beside the flash runs the schedule; firmware steps the starts. | datapath diagram: page buffer -> statistics passes -> filter -> state slots -> events; firmware sets the start page of each page | 142 µs per page on the board. | paper Fig. datapath (figs/fig_datapath.pdf); results/X150_board_pressure.md | ③ | 45 s |
| 12 | S10 | LJH | **Board: Bit for Bit** · On pressure-channel earthquakes, the board matched the host model bit for bit. | left: board photo (Artix-7 + flash); right: table, stations / lookups / requests / bit-exact / reads | 460 requests, all bit-exact; median 6~11 pages, within q + L + s. | results/X150_board_pressure.md |  | 45 s |
| 13 | S13 | LJH | **What It Buys a Float** · On a float, the read bound buys predictability, not energy. | three rows: reads are a small share of the energy budget; time per query is known before it runs; more events come from keeping the record, not from the schedule | (verify) reads ≈ 2 % of the daily energy budget | paper Cost section; results/X141_writetime_log.md (verify) |  | 35 s |
| 14 | S14 | LJH | **Conclusion** · Start each page's warm-up at a fixed page: one answer per page, fewest reads. | chain of four boxes: a float keeps what it cannot send -> fix the start -> fewest reads (proved) -> bit-exact on the board; open items under it |  |  |  | 30 s |

## 3. Backup

| ID | 담당 | 묶음 | 제목 (질문) | 한 줄 답 | 근거 | 출처 | 위치 |
|---|---|---|---|---|---|---|---|
| B1 | HJJ | Method | Backup 1: Why not start each page from itself? | A recursive trigger then loses its warm-up and its events. | page-local start vs fixed start on pressure channels | results/X148_pressure.md; paper Lemma |  |
| B2 | HJJ | Method | Backup 2: Why not a longer continuous warm-up? | Overlapping requests then disagree on 7.9 % of station-days. | stitched-list differences, continuous vs fixed start | results/X149_consistency.md |  |
| B3 | HJJ | Method | Backup 3: Why not store every setting's state? | A checkpoint grid costs 48 B per page for each setting. | checkpoint storage vs settings | results/X143_checkpoint_model.md |  |
| B4 | HJJ | Method | Backup 4: How is ε chosen? Is 0.99 significant? | ε is fixed by rule; at 0.005 every lower bound is ≥ 0.9992. | station-bootstrap intervals of J | results/X144_disjoint_eps.md; results/X145_j_ci.md |  |
| B5 | HJJ | Evidence | Backup 5: What about the vertical seismometers? | They are a proxy; the float records pressure. | J on 20 vertical channels | results/X135 (verify file) |  |
| B6 | HJJ | Evidence | Backup 6: Does re-running raise recall? | Keeping the record raises recall; the schedule keeps answers exact. | recall with and without the record | results/X132; results/X141_writetime_log.md |  |
| B7 | HJJ | Evidence | Backup 7: Were the tests chosen after the fact? | Each rule was committed before its run. | ledger: rule commit time vs result time | supplement ledger |  |
| B8 | HJJ | Evidence | Backup 8: How does this differ from prior work? | (answer from Related Work) | table: pane / overlap-save / PRESTO vs this work | paper Related Work |  |
| B9 | LJH | Cost | Backup 9: How much energy does a lookup cost? | (verify) a lookup reads a few pages; reads are a small share. | energy per lookup vs daily budget | paper Cost section; results/X150_board_pressure.md |  |
| B10 | HJJ | Parts | Backup 10: ① Hydrophone: what is recorded? | One hydrophone at about 40 Hz. | sensor, rate, page size | paper System | ① |
| B11 | HJJ | Parts | Backup 11: ② Flash log: how are pages laid out? | Fixed-size pages in time order. | page layout | paper System; host/isp/defs.py | ② |
| B12 | LJH | Parts | Backup 12: ③ Datapath: what is inside? | Page buffer, statistics, filter and state slots. | block diagram + LUT / FF table | results/X85_slots_pareto.md | ③ |
| B13 | LJH | Parts | Backup 13: ④ Firmware: what does it do? | It steps the start pages and reads the events. | firmware loop | paper Implementation | ④ |
| B14 | HJJ | Parts | Backup 14: ⑤ Link: what fits in a message? | An event list fits; raw data does not. | answer sizes vs message size | paper Table 'Answer sizes' | ⑤ |
| B15 | HJJ | Parts | Backup 15: ⑥ Shore query: what does it carry? | A stream, an interval and a trigger setting. | query fields | paper Protocol | ⑥ |
| B16 | 공동 | Key numbers | Problem and method (1/2) | (표: what / value / slide, 쪽 번호 링크) | | | |
| B17 | 공동 | Key numbers | Evidence and hardware (2/2) | (표: what / value / slide, 쪽 번호 링크) | | | |

## 4. Key numbers (각 숫자 → 보여주는 쪽)

- **B16 Problem and method (1/2):** Float = 10 of 213 earthquakes sent (<3>); Link = a few hundred bytes per surfacing (<3>); Schedule = c(k) = s·⌊(k−L)/s⌋ (<7>); Warm-up = L = ⌈(T_s/P)·ln(1/ε)⌉ (<7>); Reads = ≤ q + L + s; none fewer (<8>); Slot cost = 430~740 LUT, about 135 FF per slot (<8>)
- **B17 Evidence and hardware (2/2):** Board = 460 of 460 requests bit-exact (<12>); Reads = median 6~11 pages; 1/124 of a midnight restart (<2>); Time = 142 µs per page (<11>); Consistency = stitched lists differ: 7.9 % vs 0 % (<10>); Picks = 27 of 27 equal streaming (<10>); Agreement = (pending X151) (<9>)
