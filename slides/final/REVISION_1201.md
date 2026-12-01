# Final deck 개정 구성안 (12/1, 12/16 발표 5분, 영어) — 구성안만, deck 파일은 확인 뒤 수정

기준: `paper/journal/ARGUMENT.md` (논증), 숫자는 `results/`. 작업 규칙은 `README.md`와 `FIGURE_STYLE.md`, 용어는 `TERMS.md` (공개 용어만). 지금 deck (`final_16`, 11/29 초안)은 page-local (PACT)이 "어느 page에서든 정확"하다는 이야기라, 12/1 결론 (page-local은 실제 data에서 call을 잃고, 인과적 lookback이 답)과 어긋난다.

## 0. 이야기 (두 층)

- **동기 층 (proposal 그대로):** data를 덜 옮기려면 node에서 검출해야 하고, software로는 계산이 병목이라 가속기가 필요하다
- **기여 층 (실제 data에서 발견):** 실제 배경이 변해 적응형 검출기가 필요하고, 그것을 page 단위로 읽으면 시작이 문제가 된다 → 과거로 정규화 (lookback), 3-slot 회로가 질의당 2 page 비용으로
- 한 줄: **"Normalize from the past, not from the page."**

## 1. 흐름 (말하는 slide 합계 4:40)

```
 S01 Title
 S02 Setting --> S03 Bottleneck                       (proposal chain)   1:00
 S04 Discovery --> S05 Logic                          (new problem)      1:10
 S06 Architecture                                                        0:40
 S07 Accuracy --> S08 System                                             1:10
 S09 Limits                                                              0:30
 S10 Summary (shown, not presented)
```

## 2. slide별

| ID | 제목 (영어) | 핵심 메시지 (영어, slide에 그대로) | 보여줄 것 | 숫자 출처 |
|---|---|---|---|---|
| S01 | Read-Path Event Detection for Archival Sensor Nodes | — | 제목, Team 16, 두 이름, 2026.12.16 | — |
| S02 | Move Less Data | "Uploading one night of 24 kHz audio takes 5.5 h over BLE; detecting on the node returns 0.8 % of the bytes." | node (sensor → flash → detector → radio) 와 host; raw 대 event 막대 | X80, X71 |
| S03 | Firmware Is the Bottleneck | "In firmware the read path is 12–72× slower than the flash; a datapath makes it flash-bound: a night scan drops from 17–65 min to 1.2–2.6 min." | 단계별 page당 시간 막대 (flash, firmware RV32IM, firmware M4 est., datapath, radio) | X80, T2, T3 |
| S04 | Real Data Break the Simple Detector | "Real backgrounds drift, so the detector must adapt — and an adaptive detector on paged reads answers a page differently depending on where the read started (15–72 % of pages)." | 요구 조건 R1–R5 다섯 줄 + page 불일치 막대 | X6b, 11/14 ECG |
| S05 | Normalize from the Past, Not from the Page | "Query-independent answers with bounded reads leave one choice: how to start. Starting from earlier pages converges; starting from the page itself lets an event raise its own threshold." | 그림 하나: page j의 시작 통계 (page 자신 vs 앞 page), 수렴식 (1−1/T)^{LP}, ρ* = 1/(kCκ) | ARGUMENT §3, T1 |
| S06 | Three Staggered State Slots | "Only L+1 detectors are alive in a contiguous query, so three slots give two-page lookback at two extra reads per query — +7.7 % logic, bit-exact on the board." | block diagram (buffer, reversed replay, 3 slots), 읽기 q+L 대 q(L+1) | X73, X38, X74, board cycles |
| S07 | Half the Calls | "On bird migration recordings, page normalization finds half the calls the stateful detector finds at equal bytes; two-page lookback matches it, also on seven independent recorders." | recall 막대 (page-local 0.22, backward 0.21, lookback 0.45, stateful 0.41) + X75 동등 구간 | X55, X62, X75 |
| S08 | What the Node Gains | "A daily night scan costs 9–22 % of the energy budget instead of 22–54 %, and lookback adds 0.3 % to queries of a minute or more." | scan 시간 · 에너지 표 | X80 |
| S09 | Limits | "The loss is confirmed on one night of six recorders; on other recordings it is smaller (−0.05, exploratory). Power is estimated, not measured on real NAND." | 세 줄 | X77, X75, ARGUMENT §6 |
| S10 | Summary (말하지 않음) | S02–S08 메시지 한 줄씩 | — | — |

## 3. 바꾸는 이유와 남길 것

- **빼는 것:** "exact from any page (L = 0)"를 장점으로 내세운 S04, S06, S09의 주장 (page-local이 정확하다는 것은 질의 일관성만이고, 실제 data에서는 call을 잃음)
- **남기는 것:** PACT 하드웨어의 bit-exact 검증, 메모리 정렬의 읽기 식 (reads = q + L + M + H는 S06의 q + L로 이어짐), ECG · 범용 검출기 비교는 backup으로
- **그림:** FIGURE_STYLE 규칙 (Visio 도식, Origin 그래프, 둥근 모서리 · 채도 높은 색 금지). S05 그림과 S06 block diagram은 새로 그려야 함. S03, S07, S08 막대는 결과 파일에서 Origin으로
- **담당:** 원래 S05 · S07이 LJH였다. 새 구성의 담당은 지환님과 합의 필요 (Kakao 초안에 포함)

## 4. 할 일 (확인 뒤)

1. 정진님 · 지환님이 구성 확인
2. `SLIDES.md`를 이 구성으로 바꾸고 `build_final.py`로 deck 생성, `check_final.py` 점검
3. `SCRIPT.md` 영어 script (5분), 리허설 2회
