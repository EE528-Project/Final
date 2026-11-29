# Final slide spec (12/16, 5분, 영어)

> 작업 규칙과 제출 전 확인은 proposal과 같다 (`slides/proposal/README.md` 1–3절: CAMEL template, 맑은 고딕 20pt 이상, slide 하나 = 메시지 하나, 담당 표시 shape, `[slides]` commit).
> 이 문서는 **HJJ 초안 (2026-11-29)**. LJH PhD 마감으로 branch `hjj-final`에서 HJJ가 S05, S07까지 모두 만들었다 (`README.md`). 생성: `build_final.py`, 점검: `check_final.py`
> 이야기의 근거: `tmp/me/paper/1129-esl-claim-outline.md` (C-A), 숫자는 `results/`. ESL 논문과 같은 framing을 쓴다.

## 0. 이야기 한 줄

> **"A detector whose output for each flash page depends on that page alone answers any range of a sensor node's archive exactly, with no extra flash reads — even after the host changes the filter."**

교수님 11/24 질문 3개에 대한 답이 본 발표 안에 있다:
- (1) IEEE 스타일 → 주장 하나, 그림 하나 = 증거 하나, 한계 명시 (S09)
- (2) 신호별 SOTA 비교 → 같은 front-end에서 범용 1단 6종 + ECG는 Pan-Tompkins (S07)
- (3) memory 정렬의 정량 이득 → 추가 읽기 = L + M + H 식, 창 크기 1K–8K (S08)

## 1. 흐름과 담당 (초안)

```
 S01 Title
 S02 Setting --> S03 Problem --> S04 Idea                       HJJ  1:40
 S05 How PACT works + HW                                        LJH  0:40
 S06 Exactness --> S07 Accuracy parity                          HJJ / LJH  1:00
 S08 Memory alignment --> S09 Limits                            HJJ  1:10
 S10 Summary (shown, not presented)
 B0 Backup --> B1 .. B6 --> R References
```

| ID | slide | 담당 (초안) | 시간 | 핵심 메시지 상태 |
|---|---|---|---|---|
| S01 | Title | 공동 (정리: HJJ) | | 초안 |
| S02 | Setting: archive on the node | HJJ | 0:30 | 초안 |
| S03 | Problem: history-dependent answers | HJJ | 0:40 | 초안 |
| S04 | Idea: page-local detection | HJJ | 0:30 | 초안 |
| S05 | How PACT works + hardware | LJH | 0:40 | 초안 |
| S06 | Result 1: exact from any page | HJJ | 0:30 | 초안 |
| S07 | Result 2: accuracy on par (SOTA) | LJH | 0:30 | 초안 |
| S08 | Result 3: memory alignment | HJJ | 0:40 | 초안 |
| S09 | Limits: what PACT does not buy | HJJ | 0:30 | 초안 |
| S10 | Summary (말하지 않음) | HJJ | 0 | 초안 |

- 말하는 slide S02–S09 합계 4:40 (전환 여유 20초)
- 용어 통일: "page-local" (page 하나의 함수), "front-end" (host가 정하는 16-tap filter / template), "stateful" (page 사이에 상태를 넘기는 검출기). "V9", "ROBUST" 같은 내부 이름은 쓰지 않는다
- 메시지 일관성: S04의 식 (reads = q + L + M + H)을 S06 (L), S08 (M, H)이 하나씩 증명한다

## 2. 본 발표 slide

### S01 Title
- 제목 (초안): **"Page-Local Event Detection on the Flash Read Path: Exact Answers from Any Page"**
- 보여줄 것: 제목, Team 16, 이름 두 명, `EE.50078 Digital SoC · Final Project`, 2026.12.16
- Done when: 제목 합의

### S02 Setting: The Archive Stays on the Node — HJJ, 0:30
- 핵심 메시지 (초안): "A battery sensor node keeps raw data in flash; the host later asks for the events in a time range."
- 보여줄 것: node (sensor → flash → read-path detector → radio) 와 host. 화살표 두 개: host → node "events in [a, b)?", node → host "event list (bytes)"
- 말할 것: 이 system model은 archival sensor storage 연구 (TSAR, StonesDB)가 세웠고, 실제 화산 관측망 (Volcano, OSDI 2006)이 사후 60 s 창 요청을 썼다. 우리는 그 query 결과를 raw가 아니라 event로 바꾼다
- 재료: `tmp/me/paper/1129-archival-storage-check.md` (인용 문장), References
- Done when: 그림에 "raw stays", "query later", "events only"가 보인다

### S03 Problem: Stateful Detectors Give History-Dependent Answers — HJJ, 0:40
- 핵심 메시지 (초안): "A stateful detector's answer for a page depends on what was read before it; exact answers need L extra pages, and stored state breaks when the host changes the filter."
- 보여줄 것: 막대 그림, page 하나만 읽은 query가 전체 log 결과와 같은 page 비율 (X6b, FIR history 포함, warm-up 0): running mean 84.7 %, STA/LTA 28.2 %, CFAR 88.3–93.8 %, PACT 100 %. 오른쪽에 작은 표: running mean은 warm-up 2 page에서 100 % → L = 2
- 말할 것: 상태를 page마다 저장하면 되지 않나? 저장 상태는 기록 당시 filter의 통계라, host가 filter를 바꾸면 무효다
- 재료: `results/X6b_consistency.md`, `.csv`
- Done when: L의 뜻 ("extra pages to rebuild the state")이 slide에 적혀 있다

### S04 Idea: Page-Local Detection — HJJ, 0:30
- 핵심 메시지 (초안): "Make each page's output a function of that page alone, align the window to the flash page, and keep the filter history in the page: then a q-page query reads exactly q pages."
- 식 (기호 정의 포함):
  ```
   reads = q + L + M + H
     q : pages in the query
     L : extra pages to rebuild detector state     (PACT: 0)
     M : extra page when the window is misaligned  (aligned: 0)
     H : extra read for the 16-tap filter history  (self-contained page: 0)
  ```
- 말할 것: 세 항이 모두 0이 되는 설계가 목표다. 지금 HW는 L = M = 0, H = 1 (H = 0은 page에 15 sample을 같이 저장하는 data format 변경, ESL에서 다룸)
- Done when: 네 기호가 모두 정의돼 있고 S06, S08과 같은 기호

### S05 How PACT Works + Hardware — LJH, 0:40
- 핵심 메시지 (초안): "Per page: block sums, pick the baseline with the smallest residual among 5 candidates, then τ = k·σ̂ — in 2.4 k LUT with no BRAM, bit-exact on the board."
- 보여줄 것: 왼쪽 3단계 (pass 1 block sums → 5 baseline candidates, smallest residual → τ and events), 오른쪽 SoC block diagram (RISC-V, AHB-Lite, DMA, flash emulator, detector) + 자원 표 (2,432 LUT, 2,939 FF, 36 DSP, 0 BRAM)
- 식: τ = k · σ̂ (τ: threshold, k: host가 정하는 계수, σ̂: 그 page 잔차로 정한 잡음 크기)
- 말할 것: page 사이 상태 없음. Python golden model과 board 600회 이상 bit-exact
- 재료: `SPEC/02-algorithm.md` 3.5, `SPEC/03-architecture.md`, `results/E3_bitexact.csv`, board run 결과 (LJH)
- Done when: 3단계가 HW pass와 대응, 자원 숫자가 합성 report와 같다

### S06 Result 1: Exact from Any Page (L = 0) — HJJ, 0:30
- **정정 (11/29):** 지금 RTL은 `02-algorithm.md` 113행대로 page 끝에서 열린 event를 다음 page로 잇는다 → 이 규칙에서는 98.8 % (X6). 100 %는 page 단위 event (page 끝에서 event를 닫음)일 때. slide에 둘 다 표시
- 핵심 메시지 (초안): "PACT matches the whole-log answer on 13,318 of 13,318 pages; a running mean needs 2 warm-up pages, STA/LTA more, and centred-window detectors never get there from earlier pages."
- 보여줄 것: 선 그림, x = warm-up pages (0, 1, 2), y = 불일치 page 수 (log). PACT, page median+MAD는 0에 붙어 있음. running mean 2,645 → 81 → 0, STA/LTA 10,706 → 6,448 → 100, CFAR류 약 500에서 멈춤
- 말할 것: page median+MAD도 page-local이라 0이다. 성질은 PACT 하나가 아니라 page-local 설계의 성질이고, PACT는 그중 정확도가 범용 수준인 것 (S07)
- 재료: `results/X6b_consistency.csv`, 그림 `results/fig_X6b.png` (`host/exp2/fig_x6b.py`, 11/29)
- Done when: "same front-end for all detectors", "page-scoped events" 조건이 그림 아래 적혀 있다

### S07 Result 2: Accuracy on Par with Standard Detectors — LJH, 0:30
- 핵심 메시지 (초안): "With the same front-end and bytes, PACT is as accurate as tuned generic first-stage detectors, and its ECG event list matches Pan-Tompkins."
- 보여줄 것: 왼쪽 막대 (X2, 7 신호 평균 recall at shared knob): PACT 0.874, running 0.873, CA-CFAR 0.812, … (X2 표에서 6종 모두). 오른쪽 작은 표 (X5): Se / +P, PACT 99.69 / 99.34 %, Pan-Tompkins 99.37 / 99.70 %
- 말할 것: "better"가 아니라 "on par". 교수님 질문 (2)에 대한 답: 같은 front-end, 같은 byte 조건에서 6종과 비교, ECG는 도메인 SOTA인 Pan-Tompkins
- 재료: `results/X2_report.md`, `results/X2_energy.md`, `results/X5_report.md`, `results/fig_X2.png`, `results/fig_X5.png`
- Done when: 비교 조건 (same front-end, same bytes, knob shared)이 label에 있다

### S08 Result 3: Memory Alignment — HJJ, 0:40
- 핵심 메시지 (X15 반영): "Alignment and page-locality remove the extra reads: an exact 1-page query reads 15 µJ of flash instead of 34 µJ — a 56 % node-energy saving without radio, 17 % with BLE, and no gain beyond 4–16-page queries."
- 보여줄 것: `results/fig_X15.png`. 왼쪽 막대 (exact 1-page query 읽기 energy): running mean + warm-up 2 = 33.9 µJ, page-local 어긋남 22.6, page-local 정렬 (지금 HW, H = 1) 15.0, 정렬 + 자기완결 page 11.3. 오른쪽 선: 지금 HW의 node energy 절감 vs 가장 싼 정확한 대안 — local 56 / 28 / 9 / 2 %, BLE 17 / 5 / 1 / 0 % (q = 1 / 4 / 16 / 64 page). 아래 한 줄: 창 크기 1K–8K, 정렬 여부에 정확도 차이 없음 (X3)
- 말할 것: 교수님 질문 (3)의 답. 정렬은 정확도를 잃지 않고 M을 0으로 만든다. 이득은 짧은 query에서만 있고, radio를 쓰면 4 page부터 사라진다. 이 경계를 그대로 보인다
- 재료: `results/X15_report.md`, `results/X15_energy.csv`, 그림 `host/exp2/fig_x15.py`. datasheet 추정 (측정 아님) 표시. 조건: archive 4,096 page, filter 변경 1회당 query 64개
- Done when: datasheet 추정 표시, 숫자가 X15 결과와 같다

### S09 Limits: What PACT Does Not Buy — HJJ, 0:30
- 핵심 메시지 (초안): "PACT's unique property is exactness, not efficiency: energy savings belong to any first stage, three passes cost more than a buffer on external flash, and the gain is limited to short queries."
- 보여줄 것: 3줄 표 (claim we tested / result / source)
  - "fewer bytes than other detectors" → no, on par (X2)
  - "3 passes save energy" → no, 1-pass + SRAM buffer is cheaper unless flash output < 1.88 pJ/B (X3)
  - "template re-search helps remote seismic nodes" → no, a band-passed STA/LTA does better (0.77 vs 0.52, X14 ablation)
- 말할 것: 모든 실험은 규칙을 결과보다 먼저 고정했다 (`SPEC/experiments.md`). 음성 결과도 그대로 보고한다
- 재료: `results/X2_report.md`, `results/X3_energy.md`, `results/X14_ablate.md`
- Done when: 세 줄 모두 출처 결과 파일과 숫자가 같다

### S10 Summary — HJJ (말하지 않음)
- takeaway 3개: (1) page-local = exact from any page (S06), (2) accuracy on par (S07), (3) alignment gain = short queries (S08)
- Done when: S04, S06–S08 핵심 메시지와 같은 말

## 3. Backup (B0에 제목 나열)

| ID | 제목 | 담당 | 재료 |
|---|---|---|---|
| B1 | Pre-registration: how we ran experiments | HJJ | `SPEC/experiments.md`, `SPEC/CHANGELOG.md` |
| B2 | 3-pass vs 1-pass + buffer energy (window 512–8K) | HJJ | `results/X3_energy.md` |
| B3 | Why not store state per page? (front-end change, OOB 64–128 B) | HJJ | `1129-esl-claim-outline.md` 2절 |
| B4 | Seismic: the gain was the band-pass (X14 ablation) | HJJ | `results/X14_ablate.md` |
| B5 | Node energy per query (radio dominates) | LJH | `results/X2_energy.md` |
| B6 | Board measurement details (cycles/page, core work 119×) | LJH | `results/E10_*.csv`, `S1_*` |

## 4. 남은 일

- [ ] LJH와 담당 / 핵심 메시지 합의 (카톡 초안 필요)
- [x] S06 그림 `results/fig_X6b.png`, S08 그림 `results/fig_X15.png` (HJJ, 11/29)
- [x] S08의 15.0 µJ 확정 (X15)
- [ ] S05, S07 그림과 숫자 확인 (LJH)
- [ ] 영어 script, 리허설 5:00

## 5. v3 변경 (2026-11-29, autorun T4, branch `tmp`) — `build_final.py`가 기준

요구사항 재검토 (`tmp/me/paper/1129-requirements-review.md`) 반영. 지금 deck: 본 발표 11장 (S01–S10 + S05b), backup B0–B7, References (20쪽).

| slide | 변경 | 요구사항 |
|---|---|---|
| S02 | 장면 한 줄 (ECG patch, 증상 시각 주변 질의) + archival storage / Volcano 출처 | 선배 S1 |
| S05 | v3: page를 4 KB buffer로 한 번 읽음. 자원 표 v2.1 → v3 (+1 BRAM, +44 LUT, yosys) | gate D1 |
| **S05b (새)** | Why Hardware, Not Firmware?: page당 core energy (T2 SoC sim cycle × 156 pJ): running mean fw 72.7, PACT fw 56.7, accelerator 0.5 µJ vs BLE event 전송 83 µJ. firmware가 core를 page당 7.3 ms 점유 (48 kHz node의 17 %) | 선배 S4 |
| S07 | signal별 표 (shared knob, PACT vs best other, 7 signal + mean), ECG vs Pan-Tompkins | 교수님 F2 |
| S08 | 창 크기 (1K–16K) × page register (2 KB / 4 KB) × aligned / misaligned × 1 read / 3 passes 그림 (`fig_window.png`) | 교수님 F3 |
| S09 | query 길이 한계 (X15), 결과 뒤 설계 변경 2개 공개 | gate D1 |
| B7 (새) | query 길이별 node energy (X15, 이전 S08 그림) | |
| 대본 | 610 단어 (4.4분), S05 0:30, S05b 0:30, S09 0:20 | |
