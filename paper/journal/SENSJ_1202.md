# SENSJ 1202: main.tex를 IEEE Sensors Journal 분량 (최대 10쪽)으로 다시 쓴 사본 (main_sensj.tex)

- 원본: `main.tex`, `main_tcas.tex`, `supplement.tex`는 수정하지 않았다
- 결과: `main_sensj.tex` → `main_sensj.pdf` (IEEEtran journal, main.tex와 같은 class와 package)
- build: `cd paper/journal && latexmk -pdf -interaction=nonstopmode main_sensj.tex`
- git commit 안 함

## 분량과 build 확인

| 항목 | 값 |
|---|---|
| 쪽수 (`pdfinfo`, 참고문헌 포함) | **9** (9쪽은 왼쪽 단의 참고문헌만, 오른쪽 단 비어 있음 → 실제 약 8.5쪽) |
| 단어 수 `detex main_sensj.tex \| wc -w` | 8,352 (main.tex 14,309, main_tcas.tex 11,244) |
| 단어 수 `pdftotext \| wc -w` (표, 참고문헌 포함) | 9,539 |
| abstract (공백 기준) | 250 단어 |
| Overfull \hbox | **0건** (10 pt 넘는 것도, 그 아래도 없음) |
| undefined reference / citation | **0건** |
| 표 / 그림 | 3 / 2 (Table I service-level 표, Table II start state, Table III 구현 비용; Fig. 1 budget 곡선, Fig. 2 read path) |
| 참고문헌 | 33개 (cite 안 된 bibitem 0, bibitem 없는 cite 0). 새 인용 없음 |
| 본문에 쓴 ledger ID | X55, X62, X66, X81, X82, X91, X93, X97 (8개, 모두 supplement.tex ledger에 있음). 주석의 `% results:`에만 있는 ID는 제외 |

8쪽 초과분 (최대 2쪽, $175/쪽)은 1쪽 남짓이다.

## 새 숫자 확인 (과제에서 정한 script)

```
python3 - <<'EOF'
import re,glob
src=open('main.tex').read()+''.join(open(f).read() for f in glob.glob('../../results/X8[0-9]*.md')+glob.glob('../../results/X9[0-9]*.md')+glob.glob('../../results/board_v3/X96*.md'))
b=open('main_sensj.tex').read()
num=lambda s:set(re.findall(r'(?<![\w\\])\d[\d,]*\.?\d*', s))
print(sorted(num(b)-num(src)))
EOF
```

최종 출력: **`[]`**

중간에 나온 token과 처리:
- `'16.'`, `'8.'`: 문장 끝 마침표가 붙은 것 ("from page 16.", "from page 8."). "from page 16 on", "from page 8 on"으로 고쳤다
- `'3,708'`, `'4,447'`, `'3,511'`, `'3,650'`, `'6,844'`, `'4,876,'`: 천 단위 쉼표 표기 차이 (X85, X87은 `3708`, `6844`처럼 쉼표 없이 쓰고, main.tex는 `3,708, 4,447, 4,876 and 5,515` 순서로만 씀). 값은 같다. 표와 본문을 main.tex의 표기 ("3,708, 4,447, 4,876 and 5,515 LUTs and 3,382 to 3,787 flip-flops")로 바꾸고, main.tex에 없는 folded FF 3,650과 simulation 6,844 cycle은 뺐다 (folded는 8,894 cycle과 "178 instead of 137 µs"만 남김)

script는 token이 원천에 있는지만 본다. 그래서 숫자마다 뜻 (어느 행, 어느 flash 속도, 어느 baseline)을 X80, X83, X85, X87, X89–X95, X97과 main.tex에 한 줄씩 대조했다. 대조에서 고친 것은 아래 "J10 지적 반영"에 적었다.

## 구조 (과제의 STRUCTURE를 따름)

| section | 내용 | 주 출처 |
|---|---|---|
| Abstract | 문제 → 등록 판정 (46 %, 38 %, chance 바로 위; mask +0.13; self-censoring 실패; STA/LTA) → lookback (point estimate로 0.05 이내, BirdVox에서 equivalence 안 보임; 7-recorder 동등은 secondary) → 구조 → service level (5–11배, 104 MHz; 에너지 비슷; 하루 약 1회 rescan → 이득은 session 지연) | main, X55, X62, X91, X66, X97, X93, X75, X80, X95 |
| I Introduction | 녹음기 scenario, R1–R3, page-level normalization이 endogenous인 이유, 기여 4개 (문제 → 증거 → 구조 → service level 순서) | main |
| II Related work | storage/computational storage, partitioned recursions (main.tex가 이미 인용한 Nehab로 block processing 한 문장), CFAR self-masking (Rohling, Gandhi, Gurakan), STA/LTA (Trnkoczy), PCEN, Glacier, TIIR, TiLT, panes | main |
| III System, workload, service levels | Table I (X80 수정 행: RV32IM, 최적화 Cortex-M4 bound, datapath 45 nm / sky130 두 추정, 104/32 MHz scan 시간·에너지, X95의 하루 rescan 수), compute-bound, 에너지는 이득이 아님, service level (X95), point query는 가속기 불필요 | X80, X83, X95 |
| IV Problem and analysis | R4–R6 (R6은 accuracy objective로), detector 식, start 정의, sketch는 한 문장, Observation 1 (exact arithmetic 조건), Proposition 2 (T_b < T_s 조건, Q.16 floor), Proposition 3 (제목 "a page-statistics start", 증명된 범위: k = 3에서 T_s ≤ 2,048 불성립, T_s = 8,192에서 ρ ≈ 0.51부터), Checks (ρ* 관측 문턱; 비행 call은 0.06로 이 범위 밖) | main |
| V Why page-local loses | data·protocol (10× 운영점을 같은 녹음에서 고른 경위 공개), X55/X62 loss, X91 chance, 탐색적 interpolation (Fig. 1), cause (X66, X81, X82, start 분산, page 길이), Table II (start state), within-page remedy 실패 (median, PACT, block 제거, self-censoring X97), recursive STA/LTA (X93, 합성 예측 0/12 실패 + κ 제거 사후 1–18 %) | main, X91, X97, X93 |
| VI Architecture and implementation | requirement → mechanism, datapath, staggered slot (stagger 식, folding, keep bit, reversed replay), STA/LTA lane, Table III (v4 in context 5,528 LUT / 3,832 FF, WNS 1.254 ns; OOC X85, X87, X92; sky130 X89, X90; board cycle), 검증, sky130 추정과 그 한계 | main, X85, X87, X89, X90, X92, X94 |
| VII Results across signals | design signal, seismic, 독립 녹음 (16-unit 등록 시험: primary 미판정, secondary 동등), 20-unit pool (탐색), gunshot, page-local로 충분한 조건 | main |
| VIII Limitations | main.tex의 limitation 전부 + 새 항목 (아래) | main |
| IX Conclusion | abstract와 같은 판정 문장 | |

X96: `results/board_v3/X96_board_stalta_L2.md`가 없다 (L0 csv와 run log만 있음). 그래서 board STA/LTA (X96)는 인용하지 않았다.

## main.tex 대비 뺀 것

- **Energy 절 전체** (45 nm energy model, radio별 break-even e*, Fig. energy, batch·scan 에너지, node-level 수명, LoRa duty cycle, natural-data 에너지, write-time sketch 에너지와 수명 계산, measured power 절의 상세). Table I의 scan 단위 행과 X95 service-level 문단으로 대체. write-time sketch는 "0.19 query/page 이상에서만 이득" 한 문장, board 전력은 "slot은 page-local보다 1–3 % 더" 한 문장만 남김
- Table I의 compiled-C Cortex-M4 행과 최적화 RV32IM 행 (compiled C는 각주와 본문에 secondary 수치로, 최적화 RV32IM은 본문에 cycle만)
- **Design Space 절과 Table II (families 표)**: reads는 Table II (start state)의 열로, 정의는 IV의 "Starts" 문단으로 옮김. restart-every-K, 54-value sketch, first-block start, read model 식 (2) 삭제
- Analysis의 **Heuristic C 문단 전체**와 그 등록 시험 해석 일부 (X81 숫자는 V-Cause로 옮김), robust estimator 식 (median 계수), Proposition 3의 unipolar event·backward pass 문장, Checks의 1,200 draw / 388,800 page bound 검사 / 독립 unit의 Spearman 상세, **Table III (synthetic checks)**
- Evaluation Method 절 (design signal 지표 정의는 VII 한 문단으로), Fig. lookback (design signal bytes 그림), Table acc (scoring window별 bytes), "Where page-local loses" (electrode noise 분해), Robustness 절 (SNR, seed)
- Natural Events의 상세: 2× 첫 시험 숫자 일부, page-scoped control (+0.02) 문장, matched recall 0.5 bytes, call 길이 분포, right whale smoke test와 시간 반 분할, fin whale, blue whale smoke 사후 설명, gibbon·HARP fin 선별 실패, 20-unit pool의 대체 계산
- Start state 절의 탐색적 관측 (top-energy block이 부분만 회복, call-free page의 2 % 상승과 false alarm 25 % 감소, selective shift 규칙 실패의 상세, 147-value sketch의 unseen data 결과, τ 기반 선택 읽기)
- Architecture: incremental synthesis 기준 "+1,353 LUT" 문단 (J10 M3-6의 불일치 원인), Vivado vectorless 57 mW, keep bit/reverse 세부 (swap 등), Table IV의 core energy 열과 firmware 행, PACT 설명 (한 구절만)
- Discussion의 design guidance 대부분 (VII 끝 한 문단만), spare area 72 B 계산
- 참고문헌 4개 (Oppenheim, H.264, CC2420, SX1276: 해당 문장을 뺐으므로)

## 새로 넣거나 바꾼 것 (모두 지정된 results 파일 숫자)

- Table I을 X80 수정 행 + X95로 다시 만듦: 104 / 32 MHz를 열로 나눠 범위를 섞지 않음 (J10 M3-2), sky130 행은 "idle clock gating 가정, 구현 안 됨; ungated 9.7–24.6 µJ/page" 각주
- Cortex-M4 baseline 하나: 최적화 static bound (61–94 k cycle, 0.95–1.47 ms, 9.5–14.7 µJ, X83)를 주 baseline으로 본문·표·abstract·결론에 통일. compiled C (156–199 k)는 각주와 III에 secondary로만
- firmware/flash 비: 주 baseline 기준 2.6–11배 (X83). main.tex abstract의 "2.6–47배"는 RV32IM 포함이라 쓰지 않음
- scan 속도: 104 MHz에서 0.9–1.4 vs 6.7–10.3 min (5–11배), 32 MHz에서 2.2–2.6 min (3–5배) (X80의 compute/flash 비)
- service level 문단: 시간 제한 rescan 81–125 vs 600–926/day, 에너지 20 %에서 둘 다 1.0–1.4/day, session 5 min (104 MHz에서 1 min 부분) vs 15 min, point query 0.38 vs 1.67 ms (L = 2: 0.93 vs 5.00 ms) (X95)
- X97 self-censoring: 등록 판정 그대로 (−0.187, 손실 제거 안 됨), 원인 (첫 pass가 k를 넘은 page만 바뀜: 68,040 행 중 event 수 7,601, TP 65), censoring at 3은 +0.05 (−0.137)
- X91 chance baseline, X82의 K2′ 실패 (−0.080) 공개, X81 해석을 "error aligned with the page's calls"로 약화
- X93 STA/LTA: page-local −0.35, L = 2 −0.12 (equivalence 안 보임, "recovers most" 표현 안 씀), 합성 예측 0/12 실패 + κ 제거 시 1–18 % 아래 (사후)
- FPGA v4 숫자 (X94): 5,528 LUT / 3,832 FF in context, WNS 1.254 ns, 284/284 board bit-exact. OOC는 X85 (m = 1–4), X87 (folded 3,838), X92 (+857 LUT / +183 FF, 예측 ≤ 488 미충족)
- sky130 (X89, X90): 사후 배치 추정으로만, 한계 (PDN short, IR drop 미분석, compiler SRAM 전력, 짧은 합성 test, PACT·FIFO·table 포함으로 slot 면적 분리 안 됨)를 VI 본문과 VIII에 같이

## J10 가상 리뷰 지적 반영

| 지적 | 반영 |
|---|---|
| arch M1: Cortex-M4 모델 두 개 | 최적화 bound 하나로 통일, compiled C는 secondary. 에너지는 비슷하다고 명시, 이득은 session 지연 |
| arch M1: idle gating 가정, 45 nm가 headline 하한 | Table I 각주와 III 본문에 "gating 구현 안 됨, ungated 9.7–24.6 µJ", 45 nm는 "lower bound"로만 |
| arch M3-2: 22–54 %와 9–28 %가 다른 범위 | 104/32 MHz 열 분리 |
| arch M3-3: "optimized code로 17–65 min" | 해당 문장 없음 |
| arch M3-4: one-page 추가 비용 0.4 ms/35 µJ 불일치 | X95 숫자 (0.38 → 0.93 ms)만 씀 |
| arch M3-5: sky130 µJ/page 두 값 | "9.2–10.9 µJ, 대기 core 포함 10.2–11.8 µJ"로 한 번에 설명 |
| arch M3-6: Table IV가 v4가 아님, +1,353 vs +1,168 | v4 (5,528 / 3,832, 1.254 ns)로 교체, incremental "+1,353" 삭제, OOC는 X85만 |
| arch M3-7: 465,782 vs 465,643 | X83의 465,643만 |
| arch M3-8: folded 178 µs는 simulation | "in simulation" 명시 |
| arch M3-10 / meth 4.1: abstract 과장 | 46 %·38 % 각각, lookback "point estimate로 0.05 이내 (equivalence not shown)", 7-recorder는 "secondary test" |
| arch M5: 표 overflow, Draft header, caption의 repository path, ledger ID 40개 | overfull 0, header 없음 (`\markboth{}{...}`), caption에 path 없음, ID 8개 |
| arch minor 1: "NAND flash" keyword | keyword를 "flash memory"로 |
| arch minor 8: k의 단위 | "k is in standard deviations of a Gaussian background" |
| arch minor 9: "comparable to a page read" | "(9.7–31 µJ)" 덧붙임 |
| meth 2.1: Observation 1의 exact arithmetic | "in exact arithmetic" 추가 |
| meth 2.2-1: T_b < T_s 조건 | 기여 bullet과 Proposition 2에 명시 |
| meth 2.2-2: "margin shrinks" | "the bound on this perturbation shrinks" |
| meth 2.2-4: lookback 시작도 j−L에 endogenous | "lookback's start is endogenous to page j−L" |
| meth 2.3-1: Proposition 3 제목 | "a page-statistics start can miss arbitrarily strong events" |
| meth 2.3-5 / 4.1: X93 합성 실패를 exploratory로 표기 | "registered prediction failed (0 of 12)" + κ 제거 사후 |
| meth 3-B: 10× 운영점을 같은 녹음에서 고름 | V "Data and protocol"에 공개 |
| meth 3-C: X66 mask가 energy 정의, X82 K2′ 실패, X81 surrogate 크기 미일치 | 본문 V와 VIII에 모두 적음, X81 결론 약화 |
| meth 3-D: two cod unit이 같은 configuration | VII에 남김 |
| meth 4.4: adaptive censoring baseline 없음 | X97로 답함 (Table II 행 + 본문) |
| arch M4 / meth 4.7: private repository | VIII에 "cannot be verified independently" |

반영하지 않은 것 (새 실험이나 새 숫자가 필요해서): per-block 면적·전력 표, clock gating build, 실측 MCU baseline, MCU filter accelerator 비교, QSPI timing diagram, FIR folding sweep, 최신 hardware 비교표, finite-strength 예측식, energy-matched mask control, per-call agreement (R6 직접 평가), Q.16 floor의 정량화 (원천 파일에 숫자 없음).

## Limitations에 새로 넣은 항목

- 최적화 Cortex-M4는 static bound이고 측정이 아님
- clock gating 없음 (Table I의 sky130 행은 구현 안 된 gating을 가정)
- 등록된 page-local 손실은 BirdVox 한 밤 (6 recorder), 운영점도 같은 녹음에서 고름
- 등록 규칙이 private repository에 있어 독립 검증 불가
- mask control의 call 범위는 에너지로 정의, X82 random-mask check 실패, X81 surrogate는 call page에서 오차 크기를 맞추지 않음
- pipelined scan은 다음 page 전송과 replay의 겹침을 가정하는데 single-buffer board는 이것을 보이지 않음
- sky130 수치의 한계 (VI 참조)

main.tex Limitations의 항목 (분석이 실험 뒤에 유도됨, 크기 예측 못함, design signal 탐색적, page 16 scoring, injected target, 한 밤·같은 녹음, six unit의 equivalence 검정력, precision 0.05–0.07/0.03, Baltic·right whale, sketch의 float·Gaussian·추정 에너지, mechanism 미확립, smoke test 실패, 16-unit 미판정, datasheet 에너지, FPGA·active baseline, flash emulator, L > 2의 stagger 비용, private repository)은 모두 남겼다.

## 남은 확인 거리

- IEEE Sensors J의 abstract 제한 (250 단어 안팎)에 맞췄다. 정확한 상한은 투고 시스템에서 다시 확인할 것
- 9쪽 오른쪽 단이 비어 있다. 이 단 (약 반쪽) 안에서 늘리면 9쪽 그대로이고 추가 요금도 같다. 그보다 더 넣으면 10쪽이 되어 $175가 더 든다. 되살릴 후보는 Heuristic C 요약이나 design-space 표
- Fig. 1 (fig_j_budget.pdf) 범례에는 recency-weighted sketch가 있다. 본문은 sketch를 Table II 한 행으로만 다룬다
