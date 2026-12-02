# SENSJ 1202b: main_sensj.tex 측정 중심 재구성 (ARGUMENT 18, X98, J11 minor)

- 수정한 파일: `main_sensj.tex`와 build 결과 (`main_sensj.pdf`, aux/log)뿐. `main.tex`, `main_tcas.tex`, `supplement.tex`, results, SPEC은 손대지 않음
- build: `cd paper/journal && latexmk -pdf -interaction=nonstopmode main_sensj.tex`
- git commit 안 함 (수정 전 사본: scratchpad `main_sensj_before.tex`, git의 `591eea0`과 같음)

## 확인 결과

| 항목 | 값 |
|---|---|
| 쪽수 (`pdfinfo`) | **10** (10쪽: 왼쪽 단에 Limitations 끝 · Conclusion · Data Availability · 참고문헌 시작, 오른쪽 단 참고문헌. 여유는 왼쪽 단 약 1/3) |
| Overfull \hbox | **0건** (10 pt 넘는 것도, 그 아래도 없음) |
| undefined reference / citation | **0건** (log에 LaTeX Warning 없음) |
| abstract 단어 수 (detex) | 267 |
| 표 / 그림 | 4 / 2 (Table III 새로 추가: exogenous start 비용) |

숫자 확인 script (과제에서 정한 것, `results/X*.md` 전체 + `board_v3/X96*.md` + `main.tex`):

```
python3 - <<'EOF'
import re,glob
src=open('main.tex').read()+''.join(open(f).read() for f in glob.glob('../../results/X*.md')+glob.glob('../../results/board_v3/X96*.md'))
b=open('main_sensj.tex').read()
num=lambda s:set(re.findall(r'(?<![\w\\])\d[\d,]*\.?\d*', s))
print(sorted(num(b)-num(src)))
EOF
```

최종 출력: **`[]`**

새로 쓴 숫자의 출처 (script는 token 존재만 보므로 의미도 직접 대조함):
- X98: 300 segments/unit, 16 warm-up pages, 0.200 / 0.391 / 0.417, −0.191 (−0.248 to −0.135), p = 0.031, sketch −0.020 (−0.058 to +0.019), L = 1 −0.017 (−0.049 to +0.015), L = 2 +0.026 (−0.006 to +0.057), 이전 page 통계 −0.015, events across pages −0.024 (−0.041 to −0.007), Q2 차이 0.045 (0.012 to 0.078). "all six units"는 X98 표의 unit별 값으로 확인 (Q1: 6/6 낮음, Q2: L = 2가 6/6 높음)
- X55: registered control +0.024 (−0.013 to +0.061), verdict "control differs"
- X32: 정확한 warm-up W = 4 이하 (T_s = 512), 16 (T_s = 2,048), 32 초과 (T_s = 8,192); T_s = 8,192, T_b = 32는 32 page에서 99.8 %라 "not within 32 pages"로 씀
- X64 (104 MHz, BLE DLE, design signal 기하평균): one-page query 649.3 (read to convergence) / 248.9 (L = 2) / 236.4 µJ (page-local); 64-page scan의 page당 113.4 / 105.2 / 122.0 µJ
- X64b: page 쓰기 48.1 µJ, sketch 4.05 µJ (ASIC) / 332.3 µJ (MCU), break-even 0.19, lookback 12.5 / 25.1 µJ (main.tex 표기)
- X80: 녹음 20.3 J/밤 (예산의 27 %, 최대 79 J)
- X95: one-page query 0.38 ms → L = 2 0.93 ms
- X96: STA/LTA board, L = 0 74/74 (12,836 events), L = 2 three-slot path 74/74 (13,216 events), 4,678/4,678 pages

## 바꾼 것 (절별)

1. **제목**: "Adaptive Event Detection on Archived Flash Pages: Why Page-Level Normalization Fails, Three Exogenous Starts, and a Read-Path Datapath" (running head도 맞춤)
2. **Abstract** (ARGUMENT 18 순서): (1) page-level normalization 실패, X98 matched bytes의 −0.191 (−0.248 to −0.135, 6 unit 모두)을 주 증거로, 이전 registered test · chance baseline · call-mask control · self-censoring · STA/LTA는 "in line with"; (2) 세 exogenous start (17-value sketch: 추가 읽기 없음 / converged warm-up: 충분히 읽으면 정확, 그만큼 읽기 추가 / lookback L: L 읽기, 구성상 query 모양 무관)와 X98 Q2 (lookback이 sketch보다 0.045 높음), Q3 (+0.026, equivalence not shown); (3) 세 start를 모두 지원하는 datapath, RTL · board bit-exact, Cortex-M4 **static bound** 대비 5–11배, "similar estimated energy"에 **clock gating이 구현되지 않았다는 조건**을 붙임; "Energy, not speed"로 끝냄. "equal output bytes", 46 % / 38 %, "barely above chance" (문법상 두 detector에 걸리던 문장)는 abstract에서 뺌
3. **Introduction**: R3를 "읽기 상한" 대신 "추가 읽기는 비용"으로 다시 씀. 15.3 % / 71.8 %의 출처 (design signal 7종, 각 1 configuration)를 밝힘. 근거를 찾을 수 없던 "16.8 or more warm-up pages on average"를 main.tex의 "2 to more than 32"로 바꿈. 세 exogenous start를 소개하고, contribution 3개를 (1) 실패의 증거, (2) 세 start의 정확도 · 비용 비교 (design guide; converged warm-up은 정확하고 질의당 비용이 작다는 것을 정직하게 씀), (3) 세 start를 지원하는 datapath + service level로 재구성. slot은 "option"으로 내림. 절 안내에 Section III 추가
4. **Table I**: Cortex-M4 행을 "optimized static bound"로; 각주에 녹음 에너지 (20.3 J, 27 %, 최대 79 J)와 "share는 녹음 · sensing · sleep 제외" 추가
5. **Section III (workload)**: "Energy is not the gain" 끝에 녹음 비용 문장 추가 (page 쓰기 48.1 µJ × 421,875 = 20.3 J, 예산 27 %; rescan 수는 전체 예산의 1/5을 질의에 둔다는 가정임을 명시). 마지막 정확도 문장을 X98 값 (0.200 / 0.391 / 0.417)으로 교체
6. **Section IV (problem)**: Observation 1의 "exact" 주장을 "in exact arithmetic"로 한정하고, Q.16에서는 decision이 수렴한다 (X32: W = 4 / 16 / >32)는 문장을 추가 → R3는 비용 문제라고 연결. Starts 문단에 converged warm-up과 17-value sketch를 정의 (147-value 변형도 정의). "so we do not pursue it here" 삭제
7. **Section V (loss)**: BirdVox unit을 "co-located", "natural recordings with annotated events"로 (low-power recorder 신호라는 표현 삭제). 이전 registered test는 held-out knob을 budget에 맞춰 골라 **held-out unit마다 실제 byte가 달랐다**고 명시. 새 문단 "The loss at matched bytes" (X98: 설계, 기준 D2p 하나, Q1 결과, events-across-pages 변형 −0.024). "Earlier registered tests" 문단에 **X55 registered control 실패** ("control differs", +0.024, −0.013 to +0.061)를 추가. X66 문장을 "has no effect within 0.05 … account for most" → "changes recall by less than 0.05, consistent with …"로 약화. within-page remedies 문단 끝을 Section VI로 넘김
8. **Table II**: X98 열 "Matched bytes, fresh (X98)" 추가; 열 머리에 각 열의 기준 (events across pages / page-scoped)을 명시 (J11 meth minor 5); 마지막 두 행을 "Stateful, events across pages" (registered 기준, X98 −0.024)와 "Stateful, page-scoped events" (X55 control +0.02, interpolated · X98 기준)로 나눔; W 각주를 "2 to more than 32"로
9. **PACT**: 정의가 없어 약어를 없앰. 표와 본문은 "robust page detector (an earlier page-local design of ours)", post-layout 문단도 같은 이름 (X60이 PACT를 "robust page detector"라 부름)
10. **새 Section VI "Three Exogenous Starts: Accuracy and Cost"** + 새 **Table III** (start별 추가 읽기, 추가 에너지, query 모양 무관 여부): sketch (X98 −0.020, X62 +0.00, design signal 1.13배; 쓰기 비용은 147-value 모델 4.05 / 332.3 µJ를 17-value의 **상한**으로 제시, page 쓰기 48.1 µJ 옆에), converged warm-up (정확, 질의당 649.3 대 248.9 / 236.4 µJ, 하룻밤 scan에서는 무시할 만함 → bounded read는 읽기가 비싸거나 짧은 질의가 많을 때만 binding; 결정성은 관측이지 구성상이 아님), lookback (L 읽기, 12.5 / 25.1 µJ, 0.38 → 0.93 ms, 구성상 결정성, X98 Q2 · Q3 · L = 1, STA/LTA −0.12), design guide 문단
11. **Section VII (architecture)**: 첫 문단을 "하나의 recursion unit이 세 start를 지원"으로 재작성 (register 적재 = sketch, keep bit = warm-up / page별 lookback, buffer + reversed replay, slot = contiguous lookback 선택지). slot 문단 제목을 "(option)"으로 하고 줄임 (area–reads front, L = 4 with s = 2 문장 삭제; 비용 429 LUT, folding 2,050 cycle 등은 유지). board 검증에 **X96 STA/LTA** (L = 0, L = 2 three-slot path, 74/74, 4,678/4,678) 추가. Fig. 2 caption에 keep bit의 warm-up 용도와 start state 적재 추가
12. **Section VIII**: 마지막 문장 "lookback … obtains the state"를 "exogenous start가 안전, 비용으로 고른다"로 약화
13. **Limitations**: 기존 항목 전부 유지. 추가: one night of six **co-located** recorders, X98은 같은 밤의 새 segment라 site · night 일반화가 아님, lookback 대 sketch 비교도 이 data뿐; 17-value sketch 쓰기 비용은 따로 모델링하지 않고 147-value로 상한만; converged warm-up은 X98의 별도 arm이 아님 (기준이 16 page warm-up), 정확성은 design signal에서만 관측, bounded read가 binding하는 query mix는 논증이지 측정이 아님; 앞의 두 registered sample은 byte 불일치, 첫 sample의 control 실패
14. **Conclusion**: registered verdict에 맞춤 (Q1 confirmed, Q2 lookback better than sketch, Q3 equivalence not shown); converged warm-up이 정확하고 싸다는 점, Cortex-M4 static bound, clock gating 조건, 녹음 27 %를 포함

## 지시했지만 하지 않은 것 / 판단

- **37 % 대 38 %**: 37 %라는 수치는 소스 (main.tex, results)에 없음 (X62는 0.337, 0.212, −0.125만 있음). 지시대로 본문의 기존 "38 %" (와 X55의 "46 %")를 그대로 둠. abstract와 conclusion은 X98 중심으로 바뀌면서 두 백분율을 쓰지 않음
- **17-value sketch의 쓰기 에너지**: X64b와 main.tex에는 147-value sketch (294 B, 144 products/sample)의 값만 있음. 새 숫자를 만들지 않고 "147-value의 값이 17-value의 상한"으로 썼음 (값 수 · 곱셈 수가 더 적으므로 논리적 상한). 17-value 자체의 값이 필요하면 X64b에 행을 추가해야 함
- **warm-up의 일일 예산 비율** (리뷰어가 계산한 0.07 % 등)은 소스에 없어 숫자 없이 "a small fraction of the 74 J daily budget"로 씀
- 독립 recorder 7개의 secondary equivalence (+0.000)는 abstract에서 빠졌지만 Section VIII 본문에는 그대로 있음
- "first" / "novel" 주장 없음 (남은 "first"는 모두 서수). 데이터가 battery node에서 왔다는 주장 없음 ("27 kJ battery"는 우리 node 예산)

## 남은 위험 (리뷰 기준)

- 10쪽 상한에 붙어 있음 (10쪽 왼쪽 단 약 1/3 여유). 문장을 더 넣으면 줄여야 함
- J11 major 중 이번에 다루지 않은 것: 실제 NAND 없음, double buffering 없음, Cortex-M4 실측 없음, 더 쓸모 있는 detector (PCEN 등) 없음, 다른 밤 · site 없음, multiplicity 보정 없음. 모두 Limitations 또는 기존 서술에 남아 있음
