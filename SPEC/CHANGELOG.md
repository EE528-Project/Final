# CHANGELOG

interface, 상수, algorithm 정의가 바뀔 때마다 기록한다 (날짜, 무엇, 왜, 누가 합의).

## 2026-12-11 — Deck: slot terms, two kinds of sharing, B4 warm-up term, B23 datapath flow; paper tap count [slides][P6, branch tmp]

- Deck uses 'slot' only (no 'saved state'); s = s pages share one warm-up, slots = overlapping runs share each page read, runs never share state (S07, S08, S09, S21, B4, B6, B23); S08 example separates filter history (hatched, 1 page) from rounding down to a start (rose); B4 shows the cold-start term (1-alpha)^n B0 that the warm-up drives below eps; B23 shows what a page is carried in (one BRAM = one page, slots 2 x 32 bit per run); LUT per slot 429~739. Paper: N_h = 16 filter taps (was '15 here'). Script notes for S08.

## 2026-12-11 — IoT-J review round 2 (text only) [P6, branch tmp]

- Table IV grouped by evaluation section (accuracy, board, page-local, query independence, stored record), all rows kept; recovery alternatives costed with existing numbers (full re-request: reads up to a day per recovery; state trailer: 40 of every 340-byte message); hourly restart with warm-up = fixed-start schedule with a one-hour hop (inside Prop. 3); datapath stated as a reference implementation, not an accelerator; lookup and retrieval text trimmed (full-share result kept in Table IV). Packet-loss simulation not run: the paper's case against the alternatives is query independence across overlapping requests, caches and audits, not link cost. 12 pages.

## 2026-12-11 — IoT-J pre-submission review applied [P6, branch tmp]

- sky130 estimate moved to the supplement (layout not signed off; no datapath energy claim in main text); ECG/EEG test-record source moved to the supplement; L<=15 stated as a 4-bit request-field limit; intro and discussion frame query independence as reproducible network products (9.5 % of coincidence catalogs, no cataloged earthquake changed); glosses for ComCat, iasp91 P arrivals, coda, Steim2; Table IV 'on >=90 % of stations'; Fig. 3 other runs dashed. The reported missing theta/epsilon/sigma symbols were a text-extraction artifact (pdftotext shows them). 12 pages.

## 2026-12-10 — IoT-J IEEE style, lineage terms, figures [P6, branch tmp]

- IoT-J: new title (Query-Independent Re-Runs of Recursive Event Triggers on Intermittently Connected Ocean Sensor Nodes); one punchline in abstract/intro/conclusion; IEEE intro order with roadmap; related work by lineage (overlap-save, Glacier window instances, TIIR auxiliary reset, determinism) with one differentiating sentence each; 'no associative combine' corrected; terms unified (request-relative warm-up, hop s, sigma for scale state, re-analysis query vs re-request, deployed trigger); scope rewrites and Limitations (i)-(vi); captions self-contained and every figure/table cited; figures redrawn (one symbol one meaning, eps in panels, log axis, 124x defined, Fig. 3 pages 3-12, Fig. 4 two-column at >=7 pt); refs in citation order, +5 verified; 12 pages. Decisions: tmp/me/paper/1210-revision-decisions.md; logs 1210-ieee-style-review, 1210-lineage-terms, 1210-textrev-log, 1210-figrev-log.

## 2026-11-30 — journal 초안 리뷰 J1 (7155c31)과 X55 [P6, branch tmp]

- **J1 (IoT-J 기준, 완성본 가정):** 시스템 2 / 8 / 32 / 58, 방법론 1 / 6 / 38 / 55 (L = 2 중심 재구성 + 확인된 자연 data + node 수준 에너지면 약 3 / 17 / 50 / 30). 공통 지적: 실제 이득 (stakes, workload, node 수명)이 안 보임, 강한 대안 (필터 고정 시 page당 상태 저장), datapath 에너지의 ASIC 추정, 자연 data에서 검증
- **방법론 리뷰어의 X52 재분석 (탐색):** 같은 X52 curve로 예산 5–20배에서 page-local recall −0.10 … −0.16 (구간이 0 밖), recall 약 0.5에서 page-local byte 1.53배 (1.19–1.97), 거꾸로 시작 1.65배, L = 2 0.99배 (0.86–1.15). 미리 정한 예산 2배에서는 모두 바닥이었다. → X55 (새 구간에서 확인, 규칙 3101c99)
- **공개 (X52):** BirdVox annotation 파일은 X52 규칙 commit (17:02) 2–3분 전에 받아 형식과 개수만 봤다 (검출기 결과는 보지 않음); 음성은 규칙 뒤에 받았다
- **X55 결과 (확인용, 새 구간, 판정 규칙 3101c99):** 실행 가능성 충족 (stateful 예산 10배 recall 0.407). **page-local 비용 확인:** −0.187 (−0.282 … −0.093). **거꾸로 시작은 비용을 지우지 못함:** −0.213 (−0.255 … −0.170). L = 2 +0.046 (−0.017 … +0.109): 여유 0.05의 동등은 안 보임 (위쪽, 즉 stateful보다 나을 수 있어서). L = 1 +0.013 (−0.062 … +0.088). 대조 (stateful, page 단위 event) +0.024 (−0.013 … +0.061): 규칙상 "대조 다름" (±0.03 밖)이지만 page-local 손실 (−0.19)을 page 끝 event 닫기로는 설명할 수 없음. 2차 지표 (recall 0.5의 byte)는 0.5에 닿은 unit이 2–5개뿐: page-local 1.74배 (1.24–2.45, 3 unit)
- **X56 결과 (기전 시험, 예측 규칙 95de928):** X55 구간에서 page 크기만 바꾸면 page-local 손실이 단조로 줄어든다: 43 ms −0.233, 85 ms −0.187, 171 ms −0.087, 341 ms −0.020; (8,192 − 1,024) +0.213 (+0.052 … +0.374) → **기전 지지**. 거꾸로 시작도 같은 경향, L = 2는 모든 P에서 0 근처 (+0.07 … +0.00), L = 1은 43 ms page에서 손실 (−0.065: 한 page가 call보다 짧음). 설계 규칙: lookback 길이 L × P가 event 길이를 덮어야 한다
- **X60 결과 (기전 시험, 규칙 6320d1b):** X55 구간에서 page-local 시작 상태만 바꿨다. call을 가린 시작 (oracle) +0.019 (−0.097 … +0.135), 가린 시작 − 자기 page 시작 +0.207 (+0.067 … +0.346) → **오염 지지 (M1)**. 중앙값 시작 −0.187, PACT −0.217 → **읽기 없는 robust 시작은 비용을 지우지 못함 (M2)**. 앞 page 통계 (oracle) +0.025 (−0.088 … +0.138), 쓸 때 저장 가능한 17값 sketch +0.027 (−0.089 … +0.143) → **M3, M4 결론 없음**. 평균은 lookback (L = 1 +0.013, L = 2 +0.046)과 같은 수준이지만, 6 unit 구간이 ±0.05보다 넓다
- **X60에서 잰 call 구간이 짧다:** envelope 기준 중앙값 5 ms (IQR 2–18 ms)로, annotation 상자 길이 (PB 평균 115 ms)보다 훨씬 짧다. 문턱 정의가 진폭 변조에 끊겨 짧게 잡힌 것으로 보인다. 그래서 손실 설명을 "call 길이 ≈ page 길이"에서 "page 통계에 들어간 call의 **에너지**"로 고친다. X56의 page 크기 효과도 에너지 희석과 맞는다. 원고에 반영한다
- **X57 규칙 추가 (21:00, X57 실행 전, PB 결과 없음):** X60의 Sk, Sa, M을 X57에 넣어 독립 data에서 판정한다 (`SPEC/experiments.md` X57 끝)
- **X57 결과 (PB / PB24, 규칙 189c76a + 21:00 추가):** **실행 가능성 기준 못 맞춤.** stateful 예산 10배 recall 0.148 (기준 0.3), precision 약 0.09다. 규칙대로 모든 판정은 "시험 불가"다. 참고 값 (판정 아님, page 16부터, 9 recording): page-local −0.010 (−0.071 … +0.051), 거꾸로 시작 −0.014, L = 1 +0.011, L = 2 +0.013, L = 3 +0.013, 가린 시작 +0.044, 앞 page 통계 +0.011, 17값 sketch +0.013. 진폭 검출기가 PB call에서 바닥이다 (X52와 같은 실패 형태). PB call 길이 (annotation): 평균 0.121 s, 중앙값 0.129 s
- **X57 분석 code 수정 (보고 전):** 처음 code는 21:00에 추가한 판정 (M1, M3, M4, 합침)에 실행 가능성 기준을 걸지 않고 "충분"이라고 찍었다. 규칙은 기준을 못 맞추면 "판정하지 않는다"이므로, 모든 판정에 기준을 걸도록 고치고 보고서를 다시 만들었다
- **X57 보조 분석 (44.1 kHz) 실행 안 함:** 1차 분석이 바닥 (0.148)이라, 보조 분석의 설계 규칙 시험도 판정할 수 없다. 1차의 기준 실패를 본 뒤 정했다
- **X61 결과 (규칙 b7a956d):** T1: block-trimmed (k = 2) −0.149 (−0.222 … −0.075). 손실을 없애지 못하고 일부만 회복한다 (자기 page 대비 +0.039, +0.011 … +0.067). k = 1은 −0.196, k = 4는 −0.134. T2 (설계 signal 7개): B2 / 자기 page 0.956 (0.89–1.02)로 나빠지지 않지만, B2 / stateful 1.148 (0.97–1.36)로 stateful 수준은 아니다. L = 2는 0.990. T3: sample-trimmed −0.173으로 실패한다. **그러나 진단 (event 없는 page의 평균 / (1.1829 × 중앙) 절대편차 = 1.001, IQR 0.98–1.02)은 배경이 정규 분포에 가깝다는 뜻이므로, T3에 적어 둔 기전 (꼬리 → 통계량 불일치)은 지지되지 않는다.** 가설 (2)는 기각한다
- **원리 수정 (X61 뒤, 해석):** page 안의 data로 만든 시작 (자기 page, trimmed, 중앙값, PACT, 거꾸로 시작)은 모두 그 page의 **미래** (뒤쪽의 event와 배경 변화)를 본다. stateful 상태, lookback, 앞 page sketch는 **과거만** 본다 (인과적). BirdVox와 설계 signal 7개 모두에서 stateful 수준에 닿은 것은 인과적 시작뿐이다. 가장 비인과적인 거꾸로 시작이 가장 나빴던 것 (X55 −0.21)과도 맞는다. 후속: 읽기 없는 인과적 시작 (page 첫 block 시작, 앞 page 17값 sketch)을 smoke로 먼저 보고 확인 실험을 한다
- **SM1 smoke 결과 (규칙 cdce294, 51초): NO-GO.** page 첫 128 sample 시작은 −0.139, 첫 512 sample 시작은 −0.131로, 자기 page 시작 (−0.187)보다 조금 좋을 뿐이다. 거의 인과적인데도 손실이 남는다. 원리를 고친다: 시작 상태 오차 = **미래를 보는 편향 (page 안의 event, 배경 변화) + 추정 분산 (짧은 구간) + page 사이 시간 차**. 셋을 모두 작게 하는 것은 앞 page의 **전체** 통계 (lookback, 앞 page sketch)뿐이다. X62에서는 저장 sketch (Sa)만 확인한다
- **X62 결과 (규칙 19ade7b, 확인):** A (BirdVox 새 구간 1,800개, stateful 0.337): **E1 page-local 비용 재현** (−0.125, −0.249 … −0.001). E2 저장 sketch +0.001 (−0.096 … +0.098)로 **결론 없음** (구간이 ±0.05보다 넓다; 구간을 넓히는 주된 원인은 unit 사이 변동이라 구간 수를 5배로 늘려도 별로 줄지 않았다). 앞 page 통계 (oracle) +0.007, L = 1 +0.011, L = 2 +0.040. B (설계 signal 7개): **E3 저장 sketch 1.130 (0.92–1.39)로 stateful 수준이 아니다.** 앞 page 통계 (oracle)도 1.176이다. 반면 L = 1은 1.007, L = 2는 0.990. 예측 (E2 동등, E3 stateful 수준)은 확인되지 않았다
- **원리 수정 (X62 뒤, 해석):** 앞 page의 **평균** 통계는 평균 반 page 묵은 값이다. 배경이 page 안에서 바뀌면 (설계 signal: 잡음 burst, 오디오) stateful의 최근 가중 상태와 다르다 (시간 차 오차). lookback은 recursion을 다시 돌려 이 상태를 그대로 만든다. 그래서 두 data 모두에서 stateful 수준에 닿은 것은 lookback뿐이다. 저장 sketch는 배경이 page에 비해 천천히 바뀌고 event가 드물 때만 충분하다 (BirdVox)
- **SM2 smoke 결과 (규칙 db8c256, 6분): NO-GO (근소).** BirdVox: 모든 τ에서 저장 sketch와 같다 (+0.027; L = 1 대비 +0.014). 읽는 page 비율은 τ = 1.2가 0.30, 1.5가 0.06, 2.0이 0.01이다. 설계 signal 7개: τ = 1.2가 1.054, 1.5가 1.078, 2.0이 1.105다 (sketch만 쓰면 1.130, L = 1은 1.007). τ = 1.2는 기준 1.05를 넘는다. 적응형 gate는 읽기와 정확도를 맞바꾸는 연속적인 선택지다. 결과를 본 뒤 τ를 조정해 다시 시험하지 않는다 (탐색 결과로만 쓴다)
- **원리 정리 (X55–X62, SM1–SM2):** 손실의 근본 원인은 page 통계가 검출기 상태가 아니라는 것이다. stateful 상태는 과거만 보고, 최근 sample에 무게를 둔 추정이다. page 통계에는 세 가지 오차가 있다. (1) 자기 page의 통계는 그 page의 미래를 본다. (2) 짧은 구간의 통계는 흔들린다. (3) 앞 page의 평균은 반 page 묵었다. 그래서 두 data 모두에서 stateful 수준에 닿은 것은 recursion을 다시 돌리는 lookback (L = 1–2)뿐이다. page 안에서 고치는 방법 (trimmed, 중앙값, PACT, 첫 block, 거꾸로 시작)은 모두 실패했다. 읽기 없는 sketch는 배경이 천천히 바뀌는 data (BirdVox)에서만 충분했다
- **SM3 smoke 결과 (규칙 284881e, 4초): 예측과 다름.** Belize 총성 clip 40개 (34발 채점)에서 stateful 최고 recall 0.882 (실행 가능), page-local · 거꾸로 시작 · sketch · L = 1, 2 모두 0.941 (in-sample)이다. page-local 손실이 없다. 확인 실험은 하지 않는다. 원리를 보탠다: 오염은 threshold를 event가 page 절대편차에서 차지하는 몫만큼 올린다. 총성처럼 짧고 강한 (crest factor가 큰) event는 봉우리가 올라간 threshold보다 훨씬 높아 그대로 잡힌다. 손실은 threshold 근처의 길고 약한 event (철새 call, precision 0.06)가 page의 큰 몫을 채울 때 생긴다. ECG, 지진 pick, 총성에서 비용이 없는 것과 맞는다
- **smoke 경로 정리 (11/30 밤):** SM1 첫 block (no-go), SM2 적응형 lookback (no-go, 근소), SM3 총성 (예측과 다름). PB (X57)는 확인 실험으로 돌려 1시간 넘게 걸려 실행 불가를 알았다
- **SM4 smoke 결과 (규칙 86b0f06, 22초): NO-GO.** X55 구간의 252 call에서 "page-local 손실 call" (D2는 잡고 R2w는 놓침)의 비율은 SNR 하위 / 중간 / 상위 1/3이 0.036 / 0.202 / 0.429다. 약한 call에 몰린다는 가설과 반대다. 약한 call은 두 검출기 모두 거의 못 잡는다 (stateful 0.071). page 몫 상위 1/3은 0.354로 하위 0.089보다 높다. 하지만 stateful이 잡은 call만 보면 (탐색, 결과를 본 뒤의 계산), page-local이 놓치는 비율은 SNR 1/3별로 0.51 / 0.61 / 0.55, page 몫 1/3별로 0.54 / 0.56 / 0.50으로 거의 같다. call 하나의 세기나 몫으로는 손실을 설명하지 못한다. X63은 하지 않는다
- **원리 수정 (SM3, SM4 뒤, 해석):** page 통계는 event가 있는 page에서만 threshold를 올린다. 하나의 knob으로는 이 선택적인 올림을 되돌릴 수 없다. knob을 낮추면 다른 모든 page에서 false alarm이 늘어 byte 예산을 넘기 때문이다. 운영점이 threshold에 민감할수록 (precision 0.06인 철새 call) 작은 올림으로도 잡을 수 있는 call의 절반쯤을 잃는다. 총성처럼 봉우리가 threshold보다 훨씬 높은 event는 여유가 있어 잃지 않는다
- **X64 결과 (node 수준 model, 규칙 b84a68a):** 한 page 질의의 최저 에너지 option은 overhead를 넣은 radio 비용으로 BLE (DLE 있음 · 없음) 거꾸로 시작, 802.15.4 L = 2, LoRa L = 2다. PHY 값으로는 BLE 거꾸로 시작, 802.15.4 L = 1, LoRa L = 2다. **순위는 거의 그대로다** (J2 시스템 리뷰의 "뒤집힌다"는 이 model에서는 맞지 않음). 연속 질의 (8 page, 64 page)는 거의 모든 radio에서 slot lookback이 가장 싸다. 읽기 에너지를 27 µJ (32 MHz QSPI)로 올려도 BLE는 거꾸로 시작, LoRa는 L = 2다. 802.15.4 한 page는 L = 1 (overhead) / 거꾸로 시작 (PHY)으로 바뀐다. raw 전송은 datapath보다 3.3배 (BLE) – 8배 (LoRa) 비싸다. 같은 lookback을 MCU firmware로 하면 BLE에서 25–31 % 더 들고, LoRa에서는 차이가 거의 없다 (radio가 지배). 수명은 센싱과 쓰기를 뺀 값이라 sleep (39.5 µW)이 지배한다: 하루 100 질의에서 LoRa는 page-local 6.2년, L = 2 7.1년, raw 1.2년
- **SM5 smoke 결과 (규칙 68c034b, 4분): GO (Sp).** 짝마다 정확한 최근 가중 write-time sketch (Sp, page당 147값)는 BirdVox (X55 구간)에서 stateful 대비 −0.001 (−0.029 … +0.026), L = 1 대비 −0.014이고, 설계 signal 7개에서 stateful 대비 0.996 (0.95–1.04), L = 1 대비 0.989다. 리뷰 M6 그대로의 54값 sketch (Sr)는 BirdVox +0.031이지만 설계 signal에서 L = 1 대비 1.082로 기준 (1.03)을 못 맞췄다 (Noise+inj 10.24 % vs Sp 5.05 %: 척도를 느린 평균 nu_Ts 둘레로 재면 Tb보다 느린 배경 변화가 척도에 들어간다). 정확한 상태의 상한 D2p (stateful, page 단위 event)는 BirdVox +0.024, 설계 1.000이다. 탐색 결과다. 규칙대로 겹치지 않는 data에서 확인 실험 (X65)을 따로 고정한다
- **원리 보강 (SM5 뒤, 해석):** 시작 상태는 과거만 보는 최근 가중 상태여야 한다. 이 상태는 읽을 때 recursion을 다시 돌려 (lookback) 만들 수도 있고, filter와 EMA가 선형 시불변이라 쓸 때 시간 상수 짝마다 filter와 무관한 충분 통계 (raw EMA와 EMA 가중 lag autocovariance)를 저장해 만들 수도 있다. page 평균 sketch (Sa)가 실패한 것은 저장 자체가 아니라 평균이 묵었기 때문이다. 쓰기 쪽의 대가는 정해진 시간 상수 menu, 모든 page의 쓰기 계산 (sample당 곱셈 144), page당 147값 저장이고, 남는 근사는 정규 분포 가정 (꼬리가 두꺼운 signal에서 척도 과대)이다
- **X64b 결과 (규칙 커밋 뒤 계산, 분석):** 4 KB page 쓰기는 48.1 µJ (datasheet typ; max 188 µJ). Sp sketch의 쓰기 비용은 page당 4.05 µJ (ASIC 쓰기 경로: 계산 0.59 + 294 B 저장 3.45) 또는 332 µJ (MCU firmware, 1,038 cycle/sample 추정), 질의당 sketch 읽기 3.98 µJ다. lookback의 질의당 추가는 L = 1 12.5 µJ, L = 2 25.1 µJ다. sketch가 싸지는 손익분기는 쓴 page당 한 page 질의 0.19개 (L = 2, ASIC; max 값 0.67, 32-bit 저장 0.36)이고, MCU firmware면 쓴 page당 16개다 (사실상 없음). 24 kHz 음향 node (하루 101만 page)에서 수명은 lookback L = 2가 하루 10–10,000 질의 모두 1.42년 (page-local과 같음), sketch는 ASIC 1.32년 (−7 %), MCU 0.19년이다. 저장 용량은 7.2 % (32-bit 14.4 %) 늘고, sketch는 쓸 때 정한 9개 (Tb, Ts) 짝만 지원한다. → 같은 상태를 만드는 두 방법 중, 질의가 쓴 page의 일부만 건드리는 archival node에서는 읽을 때 만드는 lookback이 훨씬 싸다 (3 slot의 근거)
- **R1 결과 (규칙 82dd84f, 탐색 재분석):** 보간 recall (rho = 10, envelope 선형 보간, 구조는 다른 unit에서 선택)과 D2p (page 단위 event stateful) 기준으로 page-local 비용은 두 표본 모두에서 남는다: X55 −0.213 (−0.316 … −0.110), X62 −0.201 (−0.241 … −0.161); 예산 3 / 5 / 20배에서도 −0.14 … −0.25. lookback은 X62에서 D2p와 ±0.05 안 (L = 1 −0.022, −0.049 … +0.005; L = 2 −0.008, −0.034 … +0.018), X55에서는 구간이 넓어 동등이 안 보인다 (L = 2 +0.033, −0.026 … +0.093). 거꾸로 시작 −0.21 / −0.24 (datapath), 중앙값 −0.21, PACT −0.23, call을 가린 시작 −0.061 (−0.147 … +0.025). 보간 지표는 등록 지표보다 구간이 훨씬 좁다 (X62 L = 2: 등록 ±0.08 → 보간 ±0.026). X62에서 D2 (page를 넘는 run)는 D2p보다 −0.045 (−0.057 … −0.032) 낮아, D2p가 datapath와 같은 조건의 기준으로 맞다. 앞 page 평균 sketch (Sa)는 X62 보간에서 −0.040 (−0.077 … −0.003)으로 작은 손실이 보인다
- **X65 결과 (규칙 812566d, 확인):** 실행 가능성 충족 (0.337). **F1 (A, 등록 지표): Sp − D2 +0.030 (−0.041 … +0.100) → 결론 없음** (구간이 ±0.05보다 넓다; unit 01이 +0.17). 보조 (보간, D2p 기준): Sp −0.011 (−0.025 … +0.002), 54값 Sr −0.053 (−0.117 … +0.010). **F2 (B, 새 injection seed): Sp / stateful 0.987 (0.81–1.21) → 보이지 않음** (Seismic에서 stateful이 recall 0.95에 닿지 않아 4 signal; 점추정은 stateful 수준이지만 구간이 넓다). 같은 새 seed에서 page-local 비용은 1.286 (1.06–1.56)으로 구간이 1 밖이다 (새 seed에서 비용 재현), L = 1 1.055, L = 2 1.031. C (unseen, 보고만): Sp는 SVDB-ECG 99.54 % (stateful 99.38), 예산 2배 recall Spike-pos 0.717 (0.706), Spike-neg 0.357 (0.366)로 꼬리가 두꺼운 signal에서도 해가 없다. Sr (54값)은 Spike-pos 0.680으로 조금 낮다. → 등록 판정으로는 Sp의 stateful 수준이 확인되지 않았다 (두 판정 모두 구간 폭 때문). 원고에는 smoke GO, 등록 판정 결론 없음 / 보이지 않음, 보간 보조 결과를 그대로 적는다
- **SM6 smoke 결과 (규칙 597a255, 26초): NO-GO.** unit별 R2w 선택 설정 (Tb 32–128, Ts 2,048–8,192, k 3.75–4.0)에서 call 252개, call 없는 page 16,580개. 자기 page 시작은 call 위치 threshold를 1.104배 (IQR 1.04–1.21; 기준 ≥ 1.10 충족), call 없는 page의 척도를 1.020배 (0.95–1.05 충족) 올리지만, call 없는 page의 false alarm이 0.749배로 줄어 기준 (0.8–1.25)을 못 맞췄다. 같은 설정의 recall은 0.413 (D2p) → 0.198. 중앙값 시작 1.096 / 0.814 / 0.250, call을 가린 시작 1.041 / 0.749 / 0.349, Sp 1.002 / 0.975 / 0.397, L = 1 1.016 / 0.904 / 0.397. 해석: 올림은 call 위치에서 크지만 (10 %) call 없는 page에서도 조금 (2 %) 있고, 운영점의 꼬리가 가팔라 2 % 올림만으로도 false alarm이 25 % 준다. 그래서 '선택적 올림'은 기준대로 지지되지 않았고, 원고의 기전 설명은 가설로 낮춘다. 중앙값 시작이 평균 시작만큼 잃는 것 (M4의 모순)은 call 위치 threshold 비가 거의 같기 때문이다 (1.096 대 1.104). X66 (확인)은 하지 않는다
- **J4 가상 리뷰 (commit 64233a4):** 시스템 0/5/38/57, 방법론 1/6/43/50 (reject 평균 53.5 %). 판단 규칙 (>50 %)에 따라 목표 venue를 IEEE Sensors Journal로 바꾼다 (`paper/journal/PLAN.md` §1). 방법론 리뷰어 지적 중 규칙 자체의 결함: R1 정의는 held-out unit의 자기 curve에서 rho = 10을 보간하므로 knob이 oracle이다 (구조만 held-out). → R1b (knob도 held-out으로 보간)를 따로 규칙으로 고정해 다시 계산한다. 또 등록 지표는 예산에 비단조 (stateful 10배 0.407 → 11배 0.373), X62 손실은 부호 뒤집기 검정 p = 0.0625 (t 구간 상한 −0.001)
- **R1b 결과 (규칙 커밋 뒤 계산, 탐색):** knob까지 held-out (다른 unit 평균 rho = 10이 되는 knob을 보간). D2p 기준: page-local X55 −0.220 (−0.313 … −0.128), X62 −0.212 (−0.277 … −0.148), 두 표본 모두 6 unit 전부 음수 (부호 뒤집기 p = 0.031, 6 unit의 최소값). L = 2 +0.026 (−0.017 … +0.068) / −0.016 (−0.059 … +0.028), L = 1 −0.014 / −0.040, Sp −0.012 (−0.036 … +0.012) / −0.014 (−0.025 … −0.004; 작지만 일관된 부족), Sa −0.012 / −0.041, 가린 시작 −0.038 (−0.110 … +0.035), 거꾸로 시작 (datapath) −0.248. D2 (page 넘는 run)는 rho가 knob에 단조가 아니라 규칙대로면 가장 작은 knob에 멈춰 rho 1.2, recall 0.15가 된다 → 이 지표에서는 D2p만 유효한 기준이다. 원고의 BirdVox 보조 지표를 R1 (knob oracle)에서 R1b로 바꾼다
- **SM7 smoke 결과 (1분): GO.** R1b 지표에서 call을 가린 시작 M −0.038, 같은 길이를 같은 page의 무작위 위치에 가린 Mr −0.197, 자기 page R2w −0.220 (D2p 대비). M − Mr +0.160 (+0.077 … +0.242), Mr − R2w +0.023. 가린 양이 아니라 call 위치의 sample이 시작을 오염시킨다. X66 (X62 구간 확인)을 고정한다
- **X66 결과 (규칙 02e210f, 확인):** X62 새 구간 1,800개, R1b 지표 (D2p 기준). **K1 확인:** M − Mr +0.127 (+0.108 … +0.147), 6 unit 모두 양수, 부호 뒤집기 p = 0.031 → call 위치를 가리면 같은 양을 무작위로 가릴 때보다 더 회복된다 (call 오염 지지). **K2 확인:** Mr − R2w +0.026 (+0.004 … +0.047) → 무작위로 가리는 것은 효과가 없다 (여유 0.05). M은 손실의 약 72 %를 회복한다 (R2w −0.212 → M −0.059, −0.121 … +0.003). 등록 지표 (2차): M −0.001, Mr −0.116, R2w −0.125. → 원리의 첫 번째 오차 (page 통계가 page 안의 event를 포함)는 확인 실험으로 지지된다. 남는 −0.06은 call 구간 밖으로 퍼진 call 에너지나 두 번째 오차 (배경 평균) 몫일 수 있다
- **SM8 smoke 결과 (규칙 b5e554c, 3.5분): GO.** 참고래 upcall (DCLDE 2013 MARU, 첫 2일, 600 구간, 채점 upcall 407개), in-sample 예산 10배 최고 recall: D2 0.354, D2p 0.334, R2w 0.209 (D2p 대비 −0.125), G1 0.283, G2 0.290, RB 0.238, Sp 0.317. precision 0.03–0.04. 원리의 예측 (손실) 방향과 같다. lookback은 D2p보다 0.04–0.05 낮다 (label 상자 중앙값 2 s, 최대 4 s라 call이 앞 page로 넘어갈 수 있음; BirdVox X56의 43 ms page에서 L = 1이 모자랐던 것과 같은 영역일 수 있다). audio 받기: 0.69 GB. → 확인 실험 X67을 나머지 5일과 독립 NEFSC 배치로 고정한다
- **X67 결과 (규칙 3272ad8, 74분): 등록한 1차 지표로는 판정 불가.** R1b는 다른 unit 평균 rho가 10이 되는 knob을 찾는데, call이 매우 드문 NEFSC 배치 (GA2016, GB2018, NEOFF2014; knob 6에서도 rho 17–171) 때문에 11 unit 중 10 unit에서 정의되지 않았다. 규칙을 쓸 때 unit 사이 call 밀도 차를 고려하지 못한 결함이다. 값이 나온 GA2016 한 unit (D2p 0.76, R2w 0.81, G2 0.77, Sp 0.66)은 보았다. 사후 변경으로 X67b (X55의 등록 2차 지표: held-out recall 0.5의 byte 비)를 계산 전에 고정한다
- **X67b 결과 (규칙 a270c6c): 판정 불가.** 다른 배치에서 recall 목표로 고른 설정의 held-out recall이 대부분 unit에서 0.5를 둘러싸지 못했다 (R2w는 0 unit). 배치마다 call 밀도와 배경이 10배 넘게 달라 knob이 옮겨 가지 않는다. 더 이상 지표를 바꿔 확인 판정을 찾지 않는다 (갈림길 문제)
- **SM9 smoke 결과 (30초): GO.** fin whale pulse (03-28, 125 Hz), in-sample 예산 3배 최고 recall: D2p 0.312 (실행 가능성 경계), R2w 0.312 (차 +0.000), G1 · G2 0.312, Sp 0.287. 원리가 예측한 '손실 없음'과 같다. X68 (나머지 6일) 규칙을 고정한다
- **X68 결과 (확인, 음성 대조군): 시험 불가.** R1b는 6일 모두 정의됐지만 D2p 평균 recall 0.297이 실행 가능성 기준 0.3에 0.003 모자란다. 기술값 (판정 아님): page-local −0.004 (−0.007 … −0.001), L = 1 · 2 0.000, Sp −0.017, D2 −0.031. 손실이 없다는 예측과 맞는 크기지만 등록 규칙대로 판정하지 않는다
- **SM10 smoke 결과 (규칙 a9350e5, 6분): 예측과 다름 (손실 없음).** 남극 대왕고래 ABZ call (casey2014, 250 Hz, BioDCASE 2025), in-sample 예산 10배 최고 recall: D2p 0.861, R2w 0.853 (차 +0.008), G1 0.868, G2 0.862, RB 0.853, Sp 0.846, D2 0.669. 원리는 실행 전에 손실을 예측했지만 틀렸다. 사후 해석 (가설): 이 data의 운영점은 recall 0.86으로 포화 쪽이라 threshold가 조금 올라도 call을 잃지 않는다 (총성 SM3의 recall 0.94와 같은 쪽). 손실이 보인 BirdVox (0.34–0.47)와 참고래 (0.1–0.45)는 가파른 쪽이었다. 이 '운영점 기울기' 조건은 사후에 붙인 것이라 다음 data에서 미리 예측으로 시험해야 한다. X69는 하지 않는다. download 누적 6.8 GB
- **SM11 결과 (규칙 커밋 뒤 계산): 가설 반박.** ABZ에서 D2p recall이 0.2–0.5인 예산 (2배 0.222, 3배 0.286)에서 page-local − D2p 평균 −0.011 (2배 −0.038, 3배 +0.015). 5배 (D2p 0.523, 범위 밖)에서는 −0.079였지만 범위를 바꾸지 않는다. → '운영점이 가파르면 손실' 가설은 이 data에서 지지되지 않았다. 원리의 사전 예측 기록: 참고래 맞음 (탐색), 총성 틀림, 대왕고래 틀림. 손실의 원인 (시작 통계 안의 call, X66 확인)과 별개로, 어느 data에서 손실이 나는지 미리 맞히는 조건은 아직 모른다. 원고에 그대로 적는다
- **J5 가상 리뷰 (commit 7fa865e):** 시스템: Sensors J 0/5/45/50, IoT-J 0/3/35/62 (상위 3개 반영 시 Sensors J 5/35/45/15, IoT-J 3/25/45/27). 방법론: Sensors J 0/6/54/40, IoT-J 0/2/33/65 (반영 시 4/34/47/15, 1/12/47/40). reject 평균 Sensors J 45 %, IoT-J 63.5 %. 공통 지적: 원고 l.218에 R1 (knob oracle) 값이 남아 있었다 (R1b 규칙 위반, 내 실수) → R1b 값으로 고침 (lookback은 ±0.05 동등이 아님). Sp −0.011 → R1b −0.014 (−0.025 … −0.004). 그림 범위 0.12–0.28. '확립', '회복하지 않음' 같은 판정을 넘는 표현, GA2016 (등록 지표가 정의된 유일한 unit, page-local이 높음) 미공개, slot 전력 '같다' (두 번째 run에서 3.38 대 3.27), supplement 참조 오류, X49 SVDB 비변별, 거꾸로 시작 0.94 µJ 비교, LoRa duty cycle, 802.15.4 L = 1 · 2 차 0.1 %를 고쳤다. 남은 큰 요구: 독립 확인 (한 밤 · 6 녹음기), 실제 flash · ASIC 수준 HW, 자연 data byte로 에너지
- **X69 결과 (규칙 커밋 뒤, 확인, 16분):** datapath의 Q.16 정수 정의로 BirdVox. **H1 확인:** 정수 page-local (R2h) − D2p: X55 −0.219 (−0.322 … −0.116), X62 −0.206 (−0.272 … −0.140). **H2 확인:** 정수 − float: page-local +0.001 / +0.006, L = 2 +0.004 / +0.004 (모두 ±0.03 안). 정수 L = 2 (GH2) − D2p +0.029 / −0.012. flight call 결론은 datapath 정의에서도 같다
- **X70 결과 (탐색, 규칙 23eb30e):** 손실 (page-local − D2p, in-sample 10배) 평균: BirdVox −0.216, 참고래 −0.049, 대왕고래 −0.008, fin 대조군 −0.005. unit 단위 Spearman: 기울기 (recall 20배 − 5배) −0.65 (p = 0.001, 가설 방향), r (label 길이 / page) −0.56 (p = 0.020), recall 수준 −0.41 (가설과 반대; BirdVox 안에서 recall 높은 unit이 더 잃음), precision −0.11, 밀도 +0.24. data 평균 4점: 밀도 +0.80 (촘촘하면 손실 작음). 대왕고래는 기울기가 가장 큰데 손실이 없어 반례다. 12월 확인 실험에서 '기울기'와 '밀도'를 미리 적은 예측 조건으로 시험한다
- **X67c 결과 (탐색, 규칙 acdcd6a, 58분):** unit 안 시간 분할 선택 (2-fold), 8 unit (GA2016, NC2018, NEOFF2014는 call이 한 절반에 몰려 제외). page-local − D2p −0.025 (−0.071 … +0.021), 부호 뒤집기 p = 0.27; Cape Cod Bay 5일은 모두 음수 (−0.01 … −0.13), NEFSC 3 unit은 +0.018 (2곳은 recall 0.00으로 바닥). L = 2 +0.001, Sp −0.002, 거꾸로 시작 −0.015. in-sample oracle의 −0.049는 held-out 선택에서 −0.025로 줄고 0을 포함한다 → 참고래는 독립 재현의 근거로 약하다
- **X71 결과 (분석, 규칙 커밋 뒤):** BirdVox 자연 byte는 모든 option이 raw의 약 0.8 %라 요청 page당 에너지는 page-local이 가장 싸다 (BLE DLE 한 page 질의 121.9 대 L = 2 147.0 µJ). 검출 call당 에너지는 page-local이 lookback의 약 1.7배다 (첫 표본 BLE 37,622 대 22,511 µJ; 둘째 48,778 대 28,397). 두 표본 · 두 workload · radio 4종에서 call당 최저는 lookback (slot)이고, 예외는 둘째 표본 LoRa 64 page scan (수렴까지 읽기와 동률, 847,247 대 847,723). 설계 signal의 page당 순위 (X64: BLE 한 page는 거꾸로 시작)와 달리, 자연 data의 검출 call당 순위는 lookback이다
- **X73 결과 (분석, 규칙 24c1883):** sky130 HD (130 nm) yosys 합성, 메모리 6개는 SRAM macro로 남김. logic 면적 slot 1개 0.487 mm², 3개 (현재) 0.525 mm², slot 2개 +0.038 mm² (+7.7 %), flip-flop 3,777 (+260; FPGA 3,649, +277와 맞음), leakage 188.5 nW (tt; slot +11.9 nW). 동적 전력은 활동 simulation이 없어 내지 않았다
- **X72 결과 (확인, 예측 시험, 25분): 결론 없음.** 대왕고래 다른 site 5곳, unit 안 시간 분할. page-local − D2p −0.069 (−0.163 … +0.025), 5곳 중 4곳 음수 (casey2017 −0.19, kerguelen2015 −0.07, maudrise2014 −0.07, kerguelen2014 −0.03; ballenyislands2015 +0.01, recall 0.12). L = 1 +0.012, L = 2 +0.019 (−0.005 … +0.043), 거꾸로 시작 −0.068, Sp −0.012. SM10 (casey2014 in-sample) 하나로 'ABZ에서 손실 없음'이라 한 것은 성급했다: 다른 site들은 예측 방향이지만 5 unit으로는 유의하지 않다. download 누적 9.7 GB
- **J6 가상 리뷰 (commit 64d5c85):** 시스템 Sensors J 0/4/38/58, IoT-J 0/2/26/72 (상위 3개 반영 시 3/25/50/22, 2/15/50/33). 방법론 Sensors J 0/5/47/48, IoT-J 0/2/30/68 (반영 시 6/38/43/13, 2/16/50/32). reject 평균 Sensors J 53 % (J5 45 %), IoT-J 70 %. 독립 data 결과 (모두 결론 없음 · 시험 불가)가 '한 밤 · 6 녹음기' 한계를 더 드러냈다. 고친 것: abstract의 '0.07 안'은 L = 2에만 (L = 1은 0.10), NEFSC 시간 분할 +0.02, 새 seed lookback 1.06 / 1.03, D2p − D2 +0.05 (X62 등록 지표), 등록 동등 시험이 6 unit으로 통과하기 어려웠다는 점 (구간 반폭 약 0.06), X72 검정력, mask의 10 ms 여유. 에너지 parameter 출처를 `results/X64_energy_sources.md`로 추적되게 옮겼다
- **X74 결과 (검증, 6분): BirdVox에서도 bit-exact.** BirdVox 구간 6개 × mode 4개 (L = 0, 1, 2, 거꾸로 시작) = 24 run 모두 PASS, 전체 요청이 golden과 bit-exact (event 6,439개), page 1,512 / 1,512에서 한 page 요청 = 전체 요청. k = 5.5인 2 trial은 일부 mode에서 event 0개라 그 경우는 약한 검증이다. simulator는 tb_soc_console을 build.sh와 같은 option으로 scratchpad에 build했다 (board 검증은 아님)
- **SM12 smoke 결과 (7분): GO (HARP LF 실행 가능).** DCLDE 2018 WAT-OC_01 참고래 upcall (HARP, 1 kHz, 64 page 구간 1,318개, label 211개 모두 file 안, 채점 call 151개), in-sample 예산 10배: D2 0.656, D2p 0.570, R2w 0.199 (−0.371), RB 0.212, G1 0.424, G2 0.450, Sp 0.550. 12월 후보의 HARP unit에서 검출기가 실행 가능하다. page-local 손실이 지금까지 가장 크고 lookback도 D2p보다 0.12–0.15 낮다 (label 상자 1.9–2.2 s = 약 1 page라 L × P가 call과 그 앞을 덮지 못할 수 있음; 설계 규칙의 예측). 이 unit은 12월 확인 실험에서 빼고 예비 DCPP-A_01로 채운다. download 누적 9.98 GB
- **12월 data download 승인 (사용자, 12/1 10시경) → X75 · SM13 규칙 (d7c558a), audio를 받기 전에 commit.** X75: 새 battery 녹음기 16 unit (DCLDE 2015 / 2018 HARP 9, SanctSound ST500 blue 3 · cod 2, BioDCASE 2), unit 안 시간 분할 2-fold, 1차 가설 하나 (R2w − D2p < 0). 규칙에서 미리 정한 것: f_w · front-end band (HARP 500 Hz [20, 100], B call 250 Hz [15, 60], cod 2 kHz [50, 400], ABZ SM10과 같음), onset만 있는 SanctSound blue는 truth = onset + 5 s, 포함 규칙 (call ≥ 10 / 절반, 예산 안 설정, D2p ≥ 0.3), 8 unit 미만이면 판정 안 함, 민감도 (site 묶음, label 구간, data 종류), G2 동등, 예측 조건 3개. 예비 unit은 따로 승인을 받을 때만. download 12.68 GB (누적 22.66 GB). 받는 즉시 soxr로 f_w까지 낮춰 int16으로 두고 원본은 지움
- **SM13 smoke 결과 (1분 미만): GO.** SoundTrap 48 kHz 경로 (ffmpeg + soxr, 이름의 시각, onset label): MB01_02 6.0 h, call 122 / 122가 file 안, 절반 21 / 77; SB01_01 12.0 h, 84 / 84, 33 / 28. D2p held-out recall 0.931, 0.790 (실행 가능). page-local과 다른 검출기는 계산하지 않았으므로 두 unit은 X75에 남는다. 결과 표의 '겹침' 열은 음수가 file 사이 빈틈 (SB01_01의 두 file은 18일 떨어짐)이라는 뜻으로, 표 머리말을 결과를 보지 않고 고쳤다
- **X75 실행 방식 (결과 전, 계산만 바꿈):** download와 겹치게 decode가 끝난 15 unit을 먼저 돌리고 (`x75.py run a ...`), kerguelen2005는 받은 뒤 따로 돈다 (`run b`). 합은 unit별이라 두 part를 합치면 한 번에 돈 것과 같다 (report에서 unit 중복을 검사). label 위치 검사: 15 unit 모두 후보 조사의 call 수와 같음. curl이 connection reset으로 한 번 멈춰 이어받기 (`-C -`, `--retry-all-errors`)를 넣었다
- **X75 실행 순서 변경 (11:52, 결과 전; 사용자 "빨리 go/no-go를"):** part a를 30분 (706 task 중 약 200) 돌린 뒤 멈추고 결과를 쓰지 않은 채 지웠다. 1차 판정과 포함 규칙에 필요한 검출기 (D2p, R2w)만 16 unit 전부에 먼저 돌리고 (`run p`, 계산의 약 37 %), 2차 검출기 (D2, G1, G2, RB, Sp)는 그 뒤 (`run s`). 검출기마다 계산이 독립이라 결과는 한 번에 돈 것과 같다. worker는 계속 2개
- **X75 1차 결과 (확인, D2p · R2w 18분): 판정 안 함 (검정력 부족, 포함 7 unit < 8).** 미리 정한 포함 규칙으로 16 unit 중 9개가 빠졌다: D2p held-out < 0.3 다섯 (WAT-BP_01 0.26, HAT-A_02 0.05, HAT-A_03 0.00, DCPP-C_01 0.23, kerguelen2005 0.15), 예산 10배를 맞추는 설정 없음 넷 (WAT-HZ_01, CINMS-B_19, DCPP-A_02, CI01_05; 가장 높은 threshold k = 6에서도 오경보 byte가 참 event byte의 10–57배, 기술). 포함 7 unit (CINMS-B_18, DCPP-A_01, CI03_04, MB01_02, SB01_01, SB01_12, greenwich2015)의 page-local − D2p는 −0.075 (−0.154 … +0.004), 부호 뒤집기 p = 0.047, 7개 중 6개 음수 (기술; 판정에 쓰지 않음). 민감도: site 묶음 −0.087 (6 묶음), label 구간 −0.058, 종류별 HARP −0.155 (2), SanctSound blue −0.087 (2), ABZ −0.039 (1), cod −0.001 (2). 예측 조건 셋 모두 지지 안 됨 (기울기 ρ = +0.14, 밀도 −0.07, 길이 / page −0.50, unit 5–7개). **실행 가능성 관점:** HARP blue whale (500 Hz) 9개 중 2개만 통과 (SM12의 HARP 참고래 1 kHz 통과가 blue whale로 옮겨 가지 않음), SoundTrap blue 3개 중 2개, cod 2개 모두, ABZ 2개 중 1개. 진폭 검출기가 HARP 저주파 blue whale data에서는 대부분 실행 불가. 예비 unit을 더하는 것은 결과를 본 뒤라 1차 판정에 쓸 수 없다
- **X75 2차 결과 (D2, G1, G2, RB, Sp; 63분): 미리 등록한 G2 동등 판정 = "lookback L = 2 동등" (확인).** 포함 7 unit에서 G2 − D2p +0.000 (−0.012 … +0.012), ±0.05 안. G1 −0.004 (−0.019 … +0.011), Sp (최근 가중 sketch) −0.004 (−0.030 … +0.021), 거꾸로 시작 RB −0.093 (−0.206 … +0.020, 기술), D2 −0.049. 인과적 시작 (lookback, sketch)은 stateful과 같고, 비인과적 시작 (page-local, 거꾸로)은 낮다 — 시작 상태 명제 (`tmp/me/paper/1201-theory.md`, T1)의 예측과 같은 순서. 1차 판정 (page-local 손실)은 여전히 판정 안 함
- **X76 후보 조사 (background agent, metadata만):** 기준을 맞는 새 unit 12개 (4.55 GB): 대구 2 (SB01_06, SB01_07), Hainan gibbon SM3 6, fin whale HARP 4. SanctSound blue_manual · cod는 사실상 다 썼다. 사용자가 "smoke 뒤 자동 진행" (최대 4.55 GB) 승인 → SM14 · X76 규칙 2cf953c (audio 전)
- **SM14 smoke 결과 (D2p만, 2분; X75 2차 run을 SIGSTOP으로 잠시 멈춰 worker 2개 유지): 두 종류 모두 NO-GO.** gibbon C (2 h, label 99 / 99, 절반 25 / 49): 앞 절반에서 가장 높은 threshold에서도 byte가 참 event의 10.7배, 뒤 절반 예산 안 최고 recall 0.10 (새벽 bird chorus가 같은 대역; call이 page의 약 14배). fin 20C (label span 60 h, 489 / 489, 절반 341 / 16): 뒤 절반에서 최소 byte가 참 event의 64배 (label이 드문 구간의 song 또는 잡음). → 규칙대로 gibbon · fin의 나머지 unit은 받지 않는다 (받은 양 0.35 GB, 누적 23.0 GB). **X76은 대구 2 unit만 남아 미리 정한 최소 8 unit에 못 미치므로 판정할 수 없다 → 대구 audio (1.27 GB)도 받지 않고 X76을 '실행 안 함 (실행 가능 unit 부족)'으로 닫는다**
- **X77 결과 (탐색, 규칙 145a990, 10초; 판정 없음):** unit 안 시간 분할로 잰 독립 unit 20개 (참고래 X67c 8, ABZ X72 5, X75 7)를 모으면 page-local − D2p −0.054 (−0.087 … −0.020), 20개 중 16개 음수, 정확한 부호 뒤집기 p = 0.002. DCLDE 2013의 5일을 한 unit으로 묶으면 16 unit, −0.054 (−0.095 … −0.013), 12/16 음수, p = 0.010. 세 시험의 결과를 다 본 뒤 모은 것이라 확인이 아니다 (원고에는 기술로만). 크기는 BirdVox (−0.21)보다 훨씬 작다
- **원고를 분석 중심으로 재구성 (사용자 "펀치라인과 data 없는 논리 논증이 없어 주장이 흔들린다", 13시):** Observation 1 (질의 모양 무관 → 창 함수, 정확한 상태는 write-time 저장), Proposition 2 (lookback 수렴: 오차 ≤ (1−1/T_s)^{LP} (|e_s0| + T_b/(T_s−T_b)|e_b0|), 시작 오차는 page j−L의 내용에 달림), Proposition 3 (비인과적 시작: 평균 0인 event가 page의 ρ*(n_on) = 1/(kCκ(1−1/T_s)^{n_on})보다 크면 SNR과 무관하게 놓칠 수 있음). 실험 뒤에 유도했다고 원고에 적음. 노트 `tmp/me/paper/1201-theory.md`
- **J7 가상 리뷰 (Sensors J, commit 4d80737):** 방법론 0/5/45/50 (상위 3개 반영 시 3/27/50/20), 시스템 1/6/40/53 (5/35/45/15). 받아들여 고친 것: "lookback만 정확도가 보장된다"는 틀림 (page j−L의 event가 lookback 시작에 들어감) → "lookback은 L에 따라 수렴, page 통계는 page 길이 말고 줄일 parameter 없음"으로; 명제 3의 조건 (평균 0, 시작 위치, T_s, page를 넘는 event, 거꾸로 시작은 다른 threshold, 인과적 시작도 앞 event에 가려질 수 있어 page-local 오차는 부호가 양쪽); 교차항을 닫힌 형태로; T1을 실패할 수 있게 다시 만듦 (단측, 표본 κ = 0.604, 0.01 grid, T_s · 시작 위치 15조합, unipolar, 앞 page event, page를 넘는 event) → page-local 첫 miss가 예측 ρ*(n_on)과 15조합 모두 0.01 안, lookback은 page j−L에 event가 있을 때만 실패, 수축 bound 1,200회 모두 성립 (최대 비 0.999); "2 %" 오기 수정; X75 동등은 page 단위 stateful (D2p) 기준 · 2차 시험 · 7 unit이라고 명시, D2 −0.049 보고; BirdVox 두 시험은 같은 6 녹음기의 서로 다른 구간; R1b "모든 녹음기"는 탐색; X77에서 smoke unit 2개를 뺀 것 명시; 설계 신호에서 인과성만으로 충분하지 않음 (앞 page sketch 1.13 vs 거꾸로 1.04); "data가 이 순서를 따른다" 삭제; 각 절반 안에서 예산을 지킨 재계산 (page-local −0.070, L = 2 −0.008); QSPI 32 MHz면 page 읽기 23–31 µJ. 받아들이지 않은 것: 없음 (진짜 SPI NAND 측정과 query latency는 12월 계획)
- **X78 결과 (탐색, 규칙 df106c8, 3분):** BirdVox 300 구간, k = 3, 9 설정. 측정한 시작 오차로 만든 eq. contract의 bound가 결정 불일치를 388,800 page 모두에서 감쌌고 (위반 0), 관측의 약 2–5배, page 단위 Spearman 대부분 +0.6 … +0.8. call 근처 (±64)에서 page-local 불일치가 약 10배 (T_s 8192: 0.0105, bound 0.041), L = 2는 0.0018 (bound 0.0022) — 수축은 0.61뿐이지만 시작 오차를 call이 없는 page j−L에서 재기 때문. J7 W3 ("L = 2 동등이 명제 2로 설명되지 않는다")에 대한 정량적 연결
- **J8 가상 리뷰 (Sensors J, commit 4830728):** 방법론 0/6/46/48 (상위 3개 반영 시 4/30/50/16), 시스템 0/5/43/52 (5/35/45/15). 두 리뷰어 모두 유도 (eq. contract, eq. selfmask)가 맞다고 확인. 고친 것: X78 call 근처 숫자를 한 행 (T_b = 128)에서, X71 L = 1 / 2 구분, 지진 관측소 범위 표현, 예측 변수 unit 수, 명제 2의 T_b ≥ T_s 경우와 L 고르는 규칙, ρ*(n_on)는 관찰 (증명은 n_e 충분조건), CA-CFAR 자기 가림 인용 (Rohling 1983), 실패할 수 없는 검사 (containment, T1 c)를 그렇게 명시, 다른 event 모양 3개 (첫 miss가 ρ*(n_on)보다 0.015 이내 아래, T_b = 128), X78에 null 예측 2개 추가 (bound의 page 순위 상관 +0.56 … +0.82가 상수 시작 오차 +0.23 … +0.58, margin 밀도 +0.01 … +0.55보다 27설정 중 26개에서 높고 1개 같음), X75 동등의 여유 (±0.05는 BirdVox 손실의 1/4, 여기 기술 손실의 2/3)와 같은 설정을 고른 cod 2 unit (T_s = 512가 4 fold 중 3), 한계에 분석이 사후 · 표준 요소이고 HARP · ABZ에서 극한 영역은 시험 안 함. 남은 공통 약점: 손실 확인이 BirdVox 한 밤 6 녹음기뿐, 실제 NAND · latency 없음
- **X79 결과 (탐색, 규칙 171e82e, 11초):** X75 unit 중 label 길이가 있는 5개 (in-sample 설정). stateful (D2p)이 잡은 call 중 page-local miss: CINMS-B_18 0.38, DCPP-A_01 0.41, greenwich2015 0.07, cod 둘 0. miss는 모든 (miss가 있는) unit에서 약한 call에 몰림 (세기와 Spearman −0.26 … −0.43, p < 1e−9; 예측 방향). page event 몫 / ρ*(n_on)은 DCPP만 +0.20 (p = 0.006), 나머지 둘은 효과 없음; call 몫도 DCPP만. 1,253개 중 684개가 몫으로는 ρ*를 넘는 page에 있으나 세기 사분위 1.06–1.37 (threshold의 배수)라 극한 영역이 아님 → 독립 data의 손실은 유한 강도 띠에서 온다
- **X80 분석 (규칙 81f9ddc) → 원고 동기 재구성 (사용자 "신호 하나로 병목과 서비스 수준을 분석해야 가속할 이유를 설명할 수 있다", "그러자"):** 24 kHz 녹음기 하룻밤 archive (421,875 page). firmware 읽기 경로는 계산에 묶임 (RV32IM 측정 9.3 ms/page, M4 추정 2.4–3.1 ms; flash의 12–72배; scan 17–65분, 하루 예산의 22–54 %), 가속기는 flash · radio에 묶임 (172 µs/page; scan 1.2–2.6분, 9–22 %), raw 전송은 5.5 h · 296 J. 같은 workload에서 page-local은 call 절반을 놓치고 L = 2는 질의당 page 2개. 원고: 서론 첫 문단을 workload · 병목으로, 새 절 "Workload and Bottleneck" (표), 기여에 workload 분석 추가, Related Work 끝에 비어 있는 질문 명시, abstract 첫 문장, BirdVox 인용 추가. 사용자의 "선행과 달리 새로 기여한 것" 질문에 대한 정리: 새 질문 (질의 때 설정한 상태 검출기의 읽기 경로 시작), 답 (인과적 시작; page 자체 정규화는 call 절반 손실, CFAR식 창 안 대책은 회복 못 함), 그것을 질의당 L page로 만드는 datapath
- **venue와 서술 방향 (사용자, 15시): IEEE TCAS-I, 아키텍처 중심.** 제목 "A Flash Read-Path Event Detector with Causal State Lookback for Archival Sensor Nodes", abstract를 가속기 중심으로 (239 단어), 서론 셋째 문단을 설계 공간으로, 기여 첫 항목을 가속기 아키텍처로, 'Datapath' 절을 'Architecture'로, 시작 방식 표를 설계 공간 표 (인과성, 하드웨어 기법, board cycle, BirdVox recall)로. 수업 발표 deck은 구성안만 먼저 (사용자 선택). 제안서와의 관계: 동기 층 = 제안서 사슬 (X80이 실제 workload로 재확인), 기여 층 = 적응형 검출기의 시작 문제와 slot 회로
- **IEEE 자문 두 건 (실험 전, 17시) → ARGUMENT 11절 (fedf51e), 원고 문장 (7a65ee1):** R6 (정확도) 추가, 축을 외생 / 내생으로, 슬로건 교체 ("수렴이 아니라 외생적이고 분산이 작은 시작"; 옛 "수렴이 아니라 인과성"은 SM1 · X61과 모순), 명제 C와 반증 기준 F1–F4, slot을 m · stagger 구조족으로 (Glacier · TIIR는 끝점), scan · sketch · 일반화 수정. 자문 판정 예측 (잘 실행 시) reject 35–40 %
- **X81 결과 (확인, 규칙 fa82e56 · 5154165, smoke SM15 GO, 포함 목록 7cedbbc를 변형 계산 전에 commit; 49초):** BirdVox 새 구간 1,800 (6 unit 모두 포함, D2p가 θ_ref에서 찾은 call 452개). 조건부 miss (unit 평균): page-local 0.775, surrogate (오차 크기를 맞춘 외생) 0.230, 앞 page 통계 0.322, L = 1 0.293, L = 2 0.163, 다음 page 통계 (lookahead) 0.314. **H-A 지지:** R = 0.302 (bootstrap 0.177 … 0.408), Holm p < 0.001 — 오차 크기가 아니라 외생성이 손실을 정함 (F1 기각). **H-B 지지:** d = −0.235 (−0.327 … −0.142), Holm p = 0.001 — lookahead도 앞 page와 같음, 시간 방향 무관 (F3 기각). **H-E 결론 없음:** Q = 1.64 (1.30 … 2.12; page j−1에 call 있는 call 34개), 예측 ≥ 2 미달, F4 (< 1.2)도 아님. 주의: θ_ref (T_b 32, T_s 8,192, k 4)에서는 모든 시작의 조건부 miss가 크다 (L = 2도 0.16) — threshold 근처 call이 많은 설정
- **X82 결과 (확인 · 조건부, 규칙 d30f25f, 35초): BirdVox 밖에서 기전 재현.** X75 손실 unit 3개 (HARP CINMS-B_18, DCPP-A_01, SoundTrap MB01_02), D2p가 찾은 call 673개. 조건부 miss — page-local / call 위치 가리기 / 무작위 가리기 / L = 2: CINMS-B_18 0.676 / 0.186 / 0.611 / 0.166, DCPP-A_01 0.803 / 0.433 / 0.697 / 0.292, MB01_02 0.206 / 0.010 / 0.113 / 0.000. **K1′ 지지:** 세 unit 모두 M < Mr, 합친 차 +0.336 (구간 bootstrap +0.295 … +0.376). K2′ (보고): 무작위 가리기 − page-local −0.080 (여유 0.05 밖, 약간의 효과). unit 선택은 손실을 본 뒤 (조건부 질문으로 등록)
- **X83 결과 (측정, 규칙 14f962d):** 최적화 firmware (FIR 완전 펼침, 계수 지역 상수, O3) 303,132 cycle / page (6.06 ms at 50 MHz), -O2판 465,643, event 수 같음 (188), full-SoC Verilator PASS. Cortex-M4 정적 하한 (TRM) 61–94 k cycle (0.96–1.47 ms at 64 MHz, SIMD 유무). flash 읽기 대비 RV32IM 16–47배, M4 2.6–11배 → 기준 (≥ 2배) 충족, 계산에 묶임 유지 (여유는 SIMD M4 + 32 MHz QSPI에서 가장 작음 2.6배). 원고의 '12–72배'를 '2.6–47배 (최적화 code)'로, Workload 표에 최적화 firmware 행 (42.6분, 26–35 J, 하루 예산의 35–48 %)
- **SPEC v4 (12/1 17시 반, E1 준비, tmp branch 예외로 공통 SPEC 수정):** `02` 3.6.4 programmable stagger (시작 page = s의 배수, page k의 답은 c(k) = s⌊(k − L)/s⌋에서 시작한 run, warm-up L … L+s−1, 읽기 ≤ q + L + s − 1; s = 1이면 3.6.2와 같음), I2 RM_CTL no-load (MULTI = 1, LOAD ≥ RM_SLOTS이면 slot을 싣지 않음; 기존 firmware LOAD 0–2와 호환). 이유: IEEE 아키텍처 자문 — L+1 slot은 필연이 아니고 m · s 구조족의 한 점 (ARGUMENT 3.5, 11절)
- **X84 결과 (검증, 규칙 ea3fa9c): 3.6.4 bit-exact.** BirdVox 6 구간 × (L, s) = (2, 2), (4, 2), 3 slot, 12 run 모두 PASS: 전체 요청 = 기준 model (page j = lookback L_j = j − c(j)), 378 / 378 page가 page별 lookback L_j 요청 (HW)과 같음. 주의 (결과를 본 뒤): 등록 6 trial의 T_s가 512 · 2048뿐이라 (2, 2)와 (4, 2)의 event 수가 trial마다 같았다 (warm-up 길이가 답을 바꾸지 않는 설정) → T_s = 8,192 보조 검사 (X84b)를 결과를 본 뒤 추가, 판정은 바꾸지 않음. RTL no-load 뒤 기존 mode 확인으로 X74를 새 시뮬레이터로 다시 돈다
- **X84b (보조, 결과를 본 뒤 추가) · X74 재실행:** T_s = 8,192에서 (2, 2) 2,289 event, (4, 2) 2,243 event로 warm-up 길이가 답을 바꾸는 설정에서도 12 / 12 bit-exact, 378 / 378 page 일치. 새 RTL (no-load)로 X74를 다시 돌린 결과 4 mode 24 / 24 bit-exact, 1,512 / 1,512 page, 결과 파일이 이전과 같음 → 기존 동작 불변. E1 1단계 (기능) 끝: 3 slot으로 L = 4 (slot 수보다 긴 lookback)를 bit-exact로
- **X85 결과 (측정, 규칙 f148d80; OOC Vivado 4 build × place 지시어 3; Tcl 경로 공백 문제를 고쳐 다시 돈 것):** LUT / FF — m = 1: 3,708 / 3,382, m = 2: 4,447 / 3,511, m = 3: 4,876 / 3,649, m = 4: 5,515 / 3,787 (DSP 38, BRAM 1 같음). WNS 3.38–5.19 ns (50 MHz 모두 충족). **P1 충족 못 함** (LUT 증분 739 / 429 / 639, ±30 % 밖; FF는 slot당 129–138로 선형). **P2 충족. P3 충족:** L = 2–6에서 m = 2는 m = 3보다 LUT 429개 적고 질의당 읽기 1–3 page 많음 → 서로 지배 안 함; keep bit (m = 1)는 한 page 질의 L+1로 최소이나 scan은 q(L+1)
- **X86 결과 (탐색 T-C, 규칙 d151714, 32초):** D2p가 찾은 call 452개. 앞 page 마지막 W sample 시작 miss 0.357 / 0.334 / 0.322, page j 처음 W sample 시작 0.374 / 0.560 / 0.775 (W = 128 / 512 / 2,048). 예측 (i) W = 512 · 2,048에서 맞음 (차 +0.227, +0.107 … +0.346, 6 / 6), W = 128은 거의 같음; (ii) 분산 효과는 작음; F2 아님. **해석 수정:** SM1 (처음 512 sample)의 손실은 분산이 아니라 page 앞부분 call의 오염 → 원고 Corollary C 문장과 abstract · 결론의 'low variance' 삭제 (외생성이 핵심, drift는 설계 신호 근거로 유지)
- **원고 Related Work 재작성 (18시 반):** PDF로 확인한 인용으로 — Summarizer의 page 경계 문장 (원문 그대로), TiLT (유한 창의 partition 무관), Blelloch/Nehab · Belletti (선형 분할 · 초기화 오차 감소), Rohling (CAGO CFAR 두 표적, 진폭 무관), Gandhi · Gurakan (lagging window), Trnkoczy (LTA 오염 · freeze), PCEN, Glacier · TIIR (programmable stagger의 양 끝), pane (associative 전제 → 우리는 공유 불가라 복사본). Rohling 중복 bibitem 삭제. 원고 15쪽
- **X87 검증 · cycle (규칙 c003644; RTL 3322153):** folding build 선택 `ISP_RM_FOLD` (02 3.6.5). 기본 build 단위 regression 110 / 0, folding build full-SoC RTL X84 12 / 12, X84b 12 / 12, X74 24 / 24 bit-exact (event 수도 병렬 build와 같음). bench (staggered L = 2): 병렬 6,844 cycle / page (137 µs), folding 8,894 (178 µs), +2,050 = detect pass 1,024 → 3,072 (F3 가 충족). **F3 나 충족 못 함:** 178 µs가 가장 빠른 flash 읽기 (129 µs)보다 김 → folding은 느린 읽기 (tR 60 µs의 199 µs, 32 MHz QSPI)에서만 R5를 지킴 (자문 예측과 같음). 면적 (F1, F2)은 OOC 진행 중
- **X87 면적 (OOC Vivado folding m = 2, 3, 4):** folding LUT / FF 3,782 / 3,582, 3,838 / 3,650, 3,949 / 3,718 (병렬 4,447 / 4,876 / 5,515 대비 −665 / −1,038 / −1,566 LUT; m = 1은 3,708). WNS 1.74–3.36 ns. **F1 · F2 충족.** E1 Pareto 완성: 면적 (병렬 / folding) × 질의당 읽기 (m, s) × page당 시간 (folding +2,050 cycle), 모든 변형 bit-exact
- **X88 (규칙 317b429, RTL · 시뮬레이션만, 사용자 결정):** `qspi_flash_port.v` (I9) + 행동 모델 testbench. 8 page 순차 + 무작위 256 = 8,448 word 오류 0, page당 16,468 clock (예측 16,464 ± 1 % 충족, 329 µs) → board flash에서는 읽기 경로가 flash에 묶임 (folding 시간 비용이 안 드러남). **첫 PASS 전 고친 것:** RTL 두 가지 (마지막 nibble 위치, stall 때 SCK를 한 clock 더 잡음 → 17,492 clock), testbench 두 가지 (`$random(k)`가 loop 변수를 덮음, 받아들인 edge 직후 data를 한 word 앞과 비교 — I4 시각과 어긋난 bench 오류). 한계: 모델과 controller를 같은 사람이 같은 해석으로 씀 → board 확인 (E2 2단계) 필요
- **N2 준비:** 사용자가 docker를 켜고 설치 병행에 동의 → `openroad/orfs:latest` (4.86 GB) pull. download 누적 약 27.9 GB
- **X89 기능 확인 (규칙 c880b43):** ASIC 전용 build 선택 `ISP_ASIC_SRAM` (pbuf를 OpenRAM `sky130_sram_1rw1r_128x256_8` 하나에: port 0 lane 쓰기, port 1 행 읽기 뒤 lane 선택, 읽기 data 유지 register) + OpenRAM 행동 모델 사본 (posedge마다 `dout = x`로 만드는 줄과 $display만 지움: 사건 시뮬레이션의 posedge 경쟁) → 단위 regression **110 / 0** (`results/X89_unit_asic_sram.log`). ORFS 첫 실행: macro 전원 pin 이름 (`vdd`/`gnd`, met3)이 platform global connect에 없어 PDN에서 멈춤 → design 전용 global connect와 macro grid (met4 strap, met3–met4 연결)를 추가 (`hw/asic/orfs/`)
- **X89 결과 (ORFS sky130, 20 ns):** 논리 cell 771,889 / 735,419 µm² (병렬 / folding, −4.7 %), SRAM macro 722,109 µm² (배치 면적의 47 %), setup WNS +6.17 / +3.67 ns, hold +0.23, 상세 배선 DRC 0 / 0, 전력 (기본 활동률, 측정 아님) 61.6 / 59.3 mW. **Q1 일부 충족:** timing · signal 배선은 충족, 그러나 제가 넣은 macro strap의 via가 macro의 met3 gnd pin 옆에 떨어져 PDN short 521곳 (IR-drop 연결 검사가 ORFS 6_report를 멈춤) → layout은 clean하지 않음, IR drop 분석 없음. 최종 수치는 `hw/asic/orfs/final_report.tcl`로 6_final.odb에서. **Q2 충족 못 함** (+47 %: X73은 작은 배열을 memory로 뺐고 여기서는 flop, 8,966 FF). **Q3 충족** (folding이 작음, 그러나 FPGA의 21 %와 달리 4.7 %). 해석: slot · folding의 면적 차이는 page buffer macro에 비해 작다
- **X90 유효성 관문 (병렬 build):** liberty에서 생성한 cell 모델 179종 (`hw/asic/sim/lib2v.py`) + 배선 뒤 `6_final.v` + RTL 사본 lockstep (`make_gl_tb.py`) → 시험 87 PASS, **25,876 clock 출력 불일치 0** (1,119 s). 생성기 첫 판은 liberty group 이름에 따옴표 둘 (`ff ("IQ","IQ_N")`)이 있으면 괄호 짝을 잃어 일부 cell의 pin이 비었음 → 고친 뒤 사용
- **원고 TCAS-I 축약본 (`paper/journal/main_tcas.tex`, 12쪽; TCAS-I는 보통 7–11쪽, 최대 14쪽):** subagent가 main.tex (15쪽)를 아키텍처 중심으로 줄임 (단어 −21 %, 결과 표 1개 · energy 그림 삭제, 실험 서술은 supplement ledger 번호로). 새 숫자 0 (기계 검사), 한계 항목 유지, 기록 `paper/journal/TRIM_1201.md`. **원래 원고의 모순 두 가지를 양쪽 다 고침:** (1) abstract · 서론의 면적이 합성 단계 X73 (0.525 mm², slot 7.7 %) → P&R X89 (0.772 mm² logic + 0.722 mm² SRAM); (2) "3 slot이면 L ≤ 2", "L extra reads" → programmable stagger 식 L + s − 1 (s = 1이면 L ≤ 2)
- **X90 결과 (규칙 fe0d362):** 유효성 관문 통과 (병렬 25,876 / folding 42,274 clock, 출력 불일치 0, 시험 87 PASS). VCD 활동 기반 전력 병렬 **76.0 mW**, folding 68.0 mW; workload 에너지 39.3 / 57.5 µJ. **P1 충족 못 함** (기본 활동률 61.6 mW의 123 %): clock gating이 없어 clock tree · flop clock pin · SRAM macro가 79 % (활동 무관), datapath 조합 논리는 기본 가정보다 4배 많이 바뀜. **P2 · P3 충족** (folding은 전력 ↓, 에너지 ×1.46 → 면적을 줄이지 에너지를 줄이지 않음). **원고 영향:** page당 13.1 µJ (76.0 mW × 172 µs)로 원고 에너지 모델의 45 nm 추정 0.25 µJ보다 훨씬 크고 page 읽기 (9.7–31 µJ)와 비슷 → "datapath = page 읽기의 2 %"는 45 nm 추정에서만 성립; 두 원고에 sky130 값을 나란히 적음 (firmware보다 훨씬 작다는 결론은 유지). 축약본은 12쪽 유지 위해 아키텍처 절의 중복 단서를 Limitations로 보내고 Vivado vectorless 12 mW 문장을 뺌
- **정정 E-1 · E-2 (J9 아키텍처 리뷰 M1 · M2, 확인함):** X80 (`host/exp2/x80.py`)이 표 I의 datapath 행에 **PACT**의 8,601 cycle / 172 µs와 PACT 에너지 1.19–1.34 µJ를 넣었음 (running-mean이 아님). abstract · 서론 · 3절 · 표 I · X90 page당 13.1 µJ가 이를 물려받음. 고침: running-mean board 값 (32-page 질의 page당 6,079–7,146 cycle = 122–143 µs), 에너지 두 경우 — 45 nm 추정 + core 1.19 µJ, sky130 활동 기반 (X90 76.0 mW, 기다릴 때 clock gating 가정) + core 10.2–11.8 µJ; clock을 끄지 않으면 9.7–24.6 µJ (읽기 129–376 µs). **결론 변화:** 하룻밤 scan 에너지는 sky130 기준 10.8–14.3 J (104 MHz) / 16.4–20.4 J (32 MHz)로 Cortex-M4 추정 16.6–22.4 / 22.2–28.5 J보다 1.4–1.6배 작을 뿐 → 에너지 이득은 작고, 가속의 주된 이유는 지연시간 (scan 0.9–2.6 min vs 17–22 min)과 R5. 두 원고 반영 (main 16쪽, main_tcas 12쪽). 남은 것: 에너지 절의 break-even 계산에 가속기 에너지 포함 여부 (리뷰 M2)
- **X91 결과 (규칙 444c51d, J9 방법론 M2):** 정답 수 재계산이 360 trial 모두 curve와 일치. X55 운영점에서 관측 − chance recall: stateful +0.295 [+0.205, +0.386], page-local +0.083 [+0.030, +0.135], L = 2 +0.311; **A3 손실 − chance 차이 +0.213 [+0.138, +0.287]** (chance 차이는 −0.025) → A1 · A2 · A3 모두 예측대로 충족 (6 unit 모두 같은 방향, sign-flip p = 1/32). precision / chance: stateful 3.8배, L = 2 3.4배, page-local 1.9배 → page-local이 chance에 가깝게 동작한다는 해석 추가 가능. 리뷰어의 '운영점이 chance 근처' 우려는 stateful · lookback에는 해당 안 됨
- **분석 과장 수정 (J9 방법론, 각 항목 확인 뒤; 두 원고):** R6 '≡ CFAR 원리' 삭제 (기준 detector의 scale도 현재 sample 포함) → 'CFAR의 정신'으로; 명제 2: 수렴률은 T_b < T_s에서, 고정소수점은 반올림 floor, 'exactly' → '같은 recursion, 오차가 줄어든 시작', L 조건은 충분조건; 명제 3: 증명 조건은 T_s ≫ P에서만 (k = 3이면 T_s ≤ 2,048에서 성립 안 함, 8,192에서 ρ ≈ 0.51부터 — 직접 계산); 따름정리 C → **Heuristic C** (u, δ 독립 가정), '수렴이 아니라' → '먼저 외생성, 남은 차이는 긴 history가 줄임' (X81 PREV 0.32, L1 0.29, L2 0.16); H-B는 동등성 시험이 아니었음을 명시; abstract · 결론 슬로건 같은 방향으로. 축약본: Checks 문단 압축, X82 · robust 문장 압축, X91 한 문장 추가, 12쪽 유지
- **v4 SPEC 추가 (12/2 0시, 사용자 '아키텍처 보강'; tmp 예외 규칙):** 02 3.7 recursive STA/LTA (slot 상태에 짧은 평균 As, v[n] = As >> 16을 τ[n]과 비교, K는 비율 k의 Q8.8). I1 tau 칸 bits[7:4] = sa, I2 RM_CTL bits[21:18] = SA (0 = 기존 running mean, 하위 호환: 기존 시험의 tau 칸 bit 4–7은 모두 0). defs: RM_TAU_SA_LSB = 4, ACCEL_RM_SA_LSB = 18 → isp_defs.vh/.h 재생성. 논증 ARGUMENT 16 (class 𝒟, 일반화된 명제 2 · 3), 규칙 X92 (RTL), X93 (software)
- **X93 결과 (규칙 4e1fc7e):** 실행 가능 (stateful STA/LTA recall 0.520). **G-1 page-local 비용 확인** (−0.347 [−0.563, −0.131]; running mean X55의 −0.19보다 큼). **G-2 L = 2 동등 안 보임** (−0.122 [−0.342, +0.099], 6 unit 검정력 부족). **합성 확인 0 / 12, 예측 실패:** 처음 놓치는 비율이 예측 ρ*의 약 0.56배. 원인 (사후 분석, 탐색): 일반화된 명제 3의 a_n ≤ (1+β)A는 맞지만 느슨함 — STA는 순간 진폭이 아니라 |d|의 평균 (≈ κA)으로 오르므로 비는 약 1/(ρ(1−1/T_s)^n) (κ 없음, k = 2에서 0.525 대 관측 0.49), 그리고 a가 T_a 동안 오르는 사이 s도 오른다. 증명된 충분조건은 참이지만 관측 문턱 공식은 running mean에서 그대로 옮길 수 없음 → ARGUMENT 16.3 수정, 원고에는 '관측 문턱은 검출기마다 다르다'로만
- **X95 결과 (규칙 9dd7762, 분석):** 수치 예측은 모두 맞음 — 시간 제한 재질의 RV32 13/일, M4 38–49, 가속기 600–926; 에너지 제한 비 (sky130 / M4) 1.54–1.57; 세션: RV32 없음, M4 30분만, 가속기 5분 이상 (104 MHz에서는 1분도 일부). **그러나 해석이 ARGUMENT 17.3과 다름:** 에너지로 제한되는 재질의 수가 모든 설계에서 하루 약 1회 (예산 20 %: 가속기 1.0–1.4, M4 0.7–0.9; scan 1회의 flash 읽기만 4–7 J) → 'R1 때문에 하루 여러 번 재scan → 처리량 SLO' 논리는 에너지 제약 아래서 성립하지 않음. 속도가 차이를 만드는 SLO는 **세션 지연** (scan이 host 연결 한 번 안에 끝나는가)뿐. 점 질의 1 s는 모든 설계가 충족. → ARGUMENT 17.4에 수정
- **X92 결과 (규칙 4e1fc7e):** 기본 build 단위 regression **122 / 0** (기존 110 + STA/LTA 12), folding build STA/LTA 8 / 8 → RTL commit. 기존 시험 하나 ('RM_CTL bits')의 기대값을 v4 register 폭 (SA [21:18]까지, I2 v4)으로 바꿈 — 첫 실행에서 정확히 이 check로 misc 18개가 실패했고, 새 SPEC의 폭을 따르는 변경이지 판정 완화가 아님. 면적 (OOC m = 3): +857 LUT (+17.6 %), +183 FF, DSP 0 → **LUT · FF 예측 충족 못 함** (가변 shift (barrel shifter) slot마다 34 bit × 2를 예측에서 빠뜨림), 50 MHz 충족. firmware: RM_CTL에 sa, tau 칸 검사에 sa 허용
- **X94 결과 (규칙 27aaee0, board, flash emulator):** v4 bitstream (Vivado가 repo 경로의 '('를 거부해 scratchpad 사본에서 build), SRAM에만 programming. 50 MHz (WNS 1.254 ns), accelerator 5,528 LUT / 3,832 FF; **E3 284 / 284 bit-exact** (STA/LTA 4 run 포함). 예측 모두 충족
- **원고 반영 (X92 · X93 · X94 · X95):** 아키텍처 절에 'Other recursive detectors' 문단 (X93의 합성 예측 실패를 탐색으로 명시), workload 절에 'Service levels' 문단 (점 질의는 가속 불필요, 에너지가 재scan을 하루 약 1회로 묶음, 가속기는 세션 SLO), Verification에 v4 board 284/284. 축약본은 'Start State' 문단을 절반으로 줄여 12쪽 유지 (새 숫자 0)
- **정정 E-3 (J10 아키텍처 리뷰, 확인함):** 원고에 Cortex-M4 추정이 둘 — compiled C 156–199 k cycle (T3, 표 I · X95가 사용)과 최적화 static bound 61–94 k (X83, '2.6–47배'가 사용). 공정한 기준은 최적화 bound → X80 · X95에 행 추가: scan 6.7–10.3 min, 10.5–15.5 J (104 MHz), 16.1–21.6 J (32 MHz); 세션 15분 이상 충족. **결론:** 최적화 M4 대비 가속기 (sky130)는 scan 시간 5–11배 빠르고 에너지는 같은 수준 (10.8–14.3 J 대 10.5–15.5 J). 원고에서 '에너지 이득'을 주장하지 않고 지연 (세션 SLO)과 R5로만
- **J10 반영 1차 (두 원고):** abstract의 과장 정정 ('about half' → 등록 시험 두 개의 46 % / 38 %, 'lookback matches' → '0.05 안, 동등 안 보임', 7 녹음기는 2차 시험임을 명시); 서론 scan 수치를 최적화 M4 기준으로 (6.7–10.3 min, 14–39 %; 'with optimized code'와 65분 RV32 혼동 제거), 가속기는 '최적화 firmware와 비슷한 에너지'; 표 I에 최적화 M4 행; STA/LTA 문장: 등록 예측 실패 (0/12)를 명시하고 κ를 뺀 식과 관측이 12개 모두 1–18 % 안 (사후, 직접 계산으로 확인); 머리글 'Draft' 삭제
- **X97 결과 (규칙 41c8340, J10 방법론 M4):** 자기 검열 시작 (검출 → 제거 → 재추정, replay 1회, 읽기 없음)은 **손실을 지우지 못함** (R2c − D2 −0.187 [−0.282, −0.093], 예측대로); 같은 k로 검열하면 이미 넘은 page만 바뀌어 recall이 page-local과 같음 (68,040 행 중 tp가 바뀐 것 65개); 문턱 3으로 검열하면 +0.05 부분 회복 (−0.137). X55 수치 재현 (0.407 / 0.220 / 0.453). → 'CFAR의 표준 해법으로는 안 되고 외부 (앞 page) 상태가 필요하다'는 근거 추가
- **IEEE Sensors J판 원고 (`paper/journal/main_sensj.tex`, 9쪽, 실질 약 8.5쪽; 사용자 venue 결정):** subagent가 main.tex에서 재구성 (문제 → 원인 증거 (X55, X62, X66, X81, X82, X91, X97, X93) → 구조 · 구현 → 서비스 수준). Cortex-M4 기준은 최적화 bound 하나, 에너지 절 (45 nm break-even)은 per-scan 표와 X95 문단으로 대체, Heuristic C · synthetic 표 · Design Space 절 삭제, 명제 3 제목 범위 수정, limitation 유지 + 추가 (M4 static bound, clock gating 없음, BirdVox 한 밤, private repository, mask · surrogate 한계, pipeline 겹침 미측정). 검사: 새 숫자 0, overfull 0, undefined 0, 'first'는 모두 서술용. 기록 `paper/journal/SENSJ_1202.md`
- **X96 결과 (규칙 573d7c8, board, flash emulator):** recursive STA/LTA (sa = 5) 74 trial — L = 0: 74 / 74 bit-exact (12,836 event), 한 page 질의 = whole 4,678 / 4,678; L = 2 (3 slot): 74 / 74 (13,216 event), 4,678 / 4,678. 예측 충족
- **J11 리뷰 (Sensors J 기준) 뒤 사용자 결정 (12/2 10:50): 측정 중심 재구성.** 확인한 사실: 수렴 warm-up (X32, W ≤ 16 at T_s ≤ 2,048)은 정확하고 질의당 약 0.4 mJ 더 (X64) → 읽기 상한 (R3)이 이 workload에서 거의 묶이지 않음; 17값 쓰기 시점 sketch는 자연 data에서 lookback만큼 (표 start state); page 쓰기 48.1 µJ → 녹음만 20.3 J/밤 (예산 27 %)이 예산 계산에서 빠짐; 등록 metric에서 held-out byte 비가 unit마다 1.9–22.4배로 같지 않음; X55 대조 (D2p − D2)는 기준 실패
- **X98 결과 (규칙 5066136; 새 구간 1,800, 기준 D2p, byte 정확히 10배):** **Q1 손실 확인** −0.191 [−0.248, −0.135], 6 unit 모두 (p = 1/32), 기준이 찾은 call의 49 % 손실 (0.200 대 0.391). **Q2 lookback이 sketch보다 나음** −0.045 [−0.078, −0.012] (sketch − L2), 6 unit 모두 — 예측 (|차| < 0.03) 빗나감, 그러나 J11 방법론 M2 ('sketch로 충분')에 반대 증거. **Q3 동등 안 보임** +0.026 [−0.006, +0.057] (상한이 0.05를 0.007 넘음). 보고: L = 1 −0.017 [−0.049, +0.015] (±0.05 안), sketch −0.020 [−0.058, +0.019], 앞 page 통계 −0.015, D2 (page 경계 넘는 event) −0.024
- **Sensors J판 재구성 (ARGUMENT 18, 10쪽):** 제목 'Why Page-Level Normalization Fails, Three Exogenous Starts, and a Read-Path Datapath'. abstract는 X98 판정 그대로 (Q1 −0.191, Q2 lookback > sketch 0.045, Q3 동등 안 보임), clock gating 미구현 조건 명시. 새 절 'Three Exogenous Starts: Accuracy and Cost' (sketch · 수렴 warm-up · lookback; warm-up은 정확하고 질의당 싸다고 정직하게, 읽기 상한은 읽기가 비싸거나 짧은 질의가 많을 때만), 예산에 녹음 20.3 J/밤, X55 대조 실패 보고, 'equal output bytes' 삭제, PACT 정의, BirdVox 'co-located'. 검사: 새 숫자 0, overfull 0, undefined 0. 기록 `paper/journal/SENSJ_1202b.md`
- **정정 E-4 (J12 방법론, 코드로 확인):** 'held-out interpolated' (`host/exp2/r1.py` `interp_held_out`, X98 1차 지표 포함)는 구조 (T_b, T_s)만 다른 unit에서 고르고 recall은 빠진 unit 자신의 recall–byte envelope에서 정확한 예산으로 읽음 = unit별 oracle 운영점 (byte는 맞지만 threshold는 옮겨지지 않음). X98 규칙 문장은 코드와 같았으나 원고 세 곳 (본문, 그림 1 caption, 표 II 각주)이 'knob을 다른 unit에서 보간'으로 잘못 씀 → 세 원고 모두 정정. Sensors J판 abstract 267 → 220단어 (판정 문장 유지), 10쪽
- **X99 결과 (규칙 7b88d01; 900 trial × 128 page, page 96–127 채점):** **T1 손실 확인** −0.132 [−0.181, −0.084] (6 unit 모두; 옮긴 threshold (b)로는 −0.185); **REF는 넓힌 grid에서도 6 unit 모두 T_s = 8,192 선택** → grid 끝 문제 해소 (예측 '절반 이상 ≥ 32,768'은 빗나감: 13 / 48); **T3 lookback L = 2 > 4-page block** (−0.054 [−0.101, −0.006]); **T4 적응형 필요** (고정 threshold −0.242); L sweep: L = 1 −0.029, L = 2 +0.028, L = 4 −0.007 [−0.021, +0.007], L = 8 +0.003 [−0.015, +0.021] → L이 커지면 기준에 수렴 (L = 2의 초과는 표본 변동 수준). REF recall 0.388 (X98의 16-page warm-up 기준 0.391과 같음)
- **Sensors J판에 X99 반영:** 'The loss at matched bytes' 문단에 X99 (내부 최적 T_s, 수렴 기준에서 −0.132, block 정규화, 고정 threshold), lookback 문단에 L sweep 수렴; 결론을 X98 · X99 기준으로 압축 (10쪽 유지, 새 숫자 0)
- **X99b 결과 (규칙 eeb7048, J13 시스템 M3 확인: G1 · G2가 하드웨어 밖 T_s = 65,536을 골랐음):** T_s ≤ 32,768로 제한 → T1 −0.129 [−0.172, −0.086] (유지); **T3 결론 없음** (4-page block − L2 −0.042 [−0.086, +0.002]) → 'lookback > block' 주장 삭제; L sweep −0.032 / +0.016 / −0.007 / +0.003; L2는 지표 (b)로 −0.018 [−0.048, +0.013]. 원고 수치를 X99b로 교체 (X99는 '65,536까지도 같은 결론'으로만)
- **X100 규칙 추가 (12:05, NBM 처리 전):** J13 방법론 리뷰의 탐색 발견 (읽기 없는 page j−2 통계 시작이 lookback L = 2와 0.01 안, page j−1보다 +0.03 / +0.07 — CFAR guard cell 효과 가설)을 독립 data에서 판정하도록 Sk, P2와 판정 N3 · N4를 X100에 추가. 원고에는 아직 반영하지 않음 (X100 결과 뒤)
- **문헌 (PDF 원문 확인, `tmp/me/paper/1202-lit-perpage.md`, PDF 15개 `tmp/me/paper/refs/perpage/`):** block마다 정규화를 다시 시작하는 발표된 검출기 — Allen 2021 (humpback archive, 75 s segment마다 PCEN), Grill & Schlüter 2017 (BAD 1위, spectrogram마다 자기 평균 빼기), PhaseNet (window마다), ConvNetQuake (월 stream마다); 인용 문장 4개를 직접 원문에서 확인. Sensors J판 서론에 한 문장 + 참고문헌 4개 ('정규화가 block보다 빠르면 무해, 우리 설정은 그 가정이 깨지는 영역'). 출처 불명이라 지적된 15.3 % / 71.8 % 문장 삭제, 낮은 precision 설명을 '10배 예산이 call당 여러 event를 허용'으로 정정, 문법 오류 수정. 10쪽
- **X100 결과 (규칙 ed9f5a0 + c067acd; NBM 유럽 야간 철새 녹음, 독립 data, 295 trial, 무작위 6 file fold):** 실행 가능 (기준 0.583). **N1 손실 재현** −0.073 [−0.088, −0.057], 6 fold 모두 (옮긴 threshold −0.053) — BirdVox보다 작음. **N2 lookback L = 2 = 기준 (동등, ±0.05)** +0.005 [−0.009, +0.019] — 처음으로 동등 판정 통과. **N3 page j−2 시작 ≈ lookback** (−0.014 [−0.031, +0.004]). **N4 간격 효과 안 보임** (−0.001) — J13의 guard-gap 가설은 독립 data에서 지지되지 않음 (예측 빗나감). sketch −0.009, page j−1 −0.007: 모든 외생적 시작이 기준의 0.01 안 → 이 data에서는 가장 싼 쓰기 시점 sketch로 충분, BirdVox의 lookback > sketch (0.045)는 재현 안 됨. 한계: fold가 녹음기 단위가 아님, label 완전성 미보장
- **Sensors J판에 X100 반영:** abstract (244단어)에 독립 data 재현 (−0.073)과 lookback 동등, '외생적 시작 모두 기준의 0.01 안 (NBM)'; 설계 지침을 'sketch가 기본, lookback은 측정상 더 나을 때'로; 결과 절에 X100 문장. 쪽수 유지를 위해 X81 문단의 탐색 문장 · 147값 sketch 행 (탐색) 삭제, within-page 문단의 틀린 'Gaussian이라 robust 이득 없음' 삭제 (median 시작이 실패하는 이유는 설명 못 한다고 명시), 하드웨어 두 문단 압축. 10쪽, 새 숫자 0
- **J14 시스템 리뷰 반영 (파일로 확인):** sky130 layout은 STA/LTA lane 이전 RTL임을 명시 (X89 · X90은 12/1, X92는 12/2), PDN short 521건 명시, abstract에 32 MHz QSPI의 3–5배 병기 (기준 MCU nRF52840의 QSPI 한계), 'recalled 0.191 fewer calls' → 'recall 0.191 lower', 표 II 기준 행 '16-page warm-up', W 범위 통일 (4 / 16 / > 32, design signal), 결론의 'exact'에 단서. abstract 250단어 이하, 10쪽
- **X100b · X98b 결과 (규칙 1a541be, J14 방법론 M1 확인):** 구조 고정 (T_b = 32) 비교. T_s = 512에서는 모든 외생적 시작 = 기준 (수축 계수 ≈ 0, 차이가 원리상 없음) → NBM의 'sketch = lookback'은 held-out 선택이 T_s = 512를 골라서 생긴 것. **T_s ≥ 2,048에서 lookback L = 2 > sketch, 두 data 모두** (NBM −0.041 · −0.024, BirdVox −0.017 · −0.042, 5–6/6 group). page-local 손실은 T_s ≥ 2,048에서 NBM −0.12, BirdVox −0.14 ~ −0.19. 구조 고정 L sweep (X99b, T_s 8,192): L = 2 / 4 / 8이 +0.001 / +0.002 / +0.003 → lookback의 '기준 초과'는 구조 선택 효과, 고정하면 단조 수렴. 예측 충족. **설계 지침 수정:** 정규화가 page보다 느리면 (T_s ≥ 2,048) lookback, 빠르면 어느 외생적 시작이든 — '기본은 sketch'는 철회
- **Sensors J판에 X100b 반영:** abstract ('T_s ≥ 2,048 고정 구조에서 두 data 모두 lookback > sketch, 512에서는 모두 같음', 246단어), 설계 지침 ('정규화가 page보다 빠르면 sketch로 충분, 느리면 lookback'), X100 문장에 T_s = 512 선택 단서와 고정 구조 수치, L sweep을 구조 고정 값으로 (기준 초과는 구조 선택 효과). 10쪽, 새 숫자 0
- **X98c 결과 (보고, 규칙 커밋 뒤 계산):** page-local 손실이 BirdVox · NBM, 지표 (a) · (b), 예산 3 / 5 / 10 / 20배의 16 칸 모두에서 구간 상한 < 0, 모든 칸 6/6 group 낮음 (예측 충족; NBM은 (a)에서 예산이 클수록 작아짐 −0.113 → −0.036). 원고에 한 문장. 결론의 'every registered test'에 X52 (2배, 결론 없음) 단서
- **J15 시스템 리뷰 반영 (확인):** 속도 비율을 X80이 계산한 값으로 (104 MHz 4.8–11.4배, 32 MHz 2.5–4.8배, M4 bound / flash 2.5–11.4배; 이전 5–11, 3–5, 2.6–11은 반올림 · 쌍 오류); '하루 재scan 약 1회'는 녹음 front end를 뺀 예산에서라는 단서; lookback 초과 설명 정정 (X99b 수렴 기준의 구조에서는 +0.001로 사라지나 X98 16-page 기준에서는 구조 고정에도 +0.026, 설명 못 함); X99 수치 출처를 X99b로 표기; 설계 지침에 4번째 선택지 (정렬된 4-page block, −0.026; 'page 자신의 event 몫이 손실을 정한다'). 명제 3과 합성 확인은 supplement 부록으로 옮기고 본문엔 요약 (리뷰어들의 반복 권고), 10쪽
- **X100c 결과 (보고, J15 방법론 M1 확인):** 리뷰어 지적이 맞음. page-local 손실은 T_s ≥ 2,048의 18칸 (세 data set × T_b) 모두 구간 < 0 (NBM 0.063–0.122). sketch − L = 2: BirdVox는 모든 T_b에서 lookback이 더 나쁘지 않음 (6칸 중 4칸 구간 < 0), **NBM은 T_b에 따라 부호가 바뀜** (T_b 32: −0.041, T_b 512 · T_s 8,192: +0.010). L = 2는 느린 구조 여러 곳에서 기준을 0.023–0.040 넘음 → X100b의 'L sweep 단조'는 T_b = 32 · T_s 8,192에서만, supplement 문구 정정. 원고: abstract와 설계 지침을 'T_b 전체에서 부호가 같은 것만' 규칙대로 다시 씀 ('빠른 정규화면 sketch로 충분, 느리면 lookback이 더 나쁘지 않지만 sketch도 확실히 나쁘진 않음'); lookback 초과는 명제 2로 설명 안 됨, '부풀린 시작 scale이 matched bytes에서 도울 수 있음'으로 서술; NBM lookback '동등'은 abstract에서 뺌 (T_s 512에서 원리상 동등). X98c · X100b · X100c를 ledger에 '이미 본 curve의 재분석'으로 표시
- **X82 규칙 이탈 발견 (J15 방법론 리뷰, 확인함):** 등록 규칙은 MB01_02 (onset만 있는 label) 상자 = [onset, onset + 10 s]인데, 코드 (42b0507)는 [onset − 5 s, onset + 5 s]로 label 중심. 원래 결과는 그대로 두고, 등록 규칙대로 `x82.py --regbox`로 다시 실행해 `results/X82_mechanism_x75_regbox.md`에 둘 다 보고한다. 판정은 등록 규칙판을 따른다
- **X82 등록 규칙판 결과 (`results/X82_mechanism_x75_regbox.md`):** HARP 두 unit은 그대로 (M < Mr), MB01_02는 M (call mask) miss 0.196 > Mr 0.021 → K1′ '모든 unit에서 M < Mr' 실패 → **판정 '지지' → '결론 없음'** (pooled +0.296, +0.246 – +0.345). 원고 · supplement 문장 정정. 원래 label 중심 결과 (+0.336, 지지)는 이탈로 표시해 남김
- **등록 시험 코드 대 규칙 감사 (`tmp/me/paper/1202-audit-rules.md`, 11개 시험; 직접 확인):** X82 같은 판정 변경 이탈 없음. 작은 이탈: (1) X99 FX가 z = y / (C σ_u)로 규칙 (y / σ_u)보다 C배 높은 threshold (x99.py:137) — FX는 가장 높은 knob에서도 6 unit 중 5에서 10배 예산에 못 닿으므로 규칙대로면 더 못 닿아 T4 '적응형 필요'는 그대로; 원고에 'grid에 기댄 판정' 단서. (2) X81 대리 시작의 j′가 j와 같을 수 있음 (약 2 %, page-local과 같아져 R을 1 쪽으로 밀 뿐 → H-A 판정 강화 방향). (3) X81 보고용 출력 두 개 (자기 knob 예산 recall, L = 2 동등성) 미계산 — 원고 인용 없음. (4) X100 파일 선택이 inline 명령이었음 → `host/tools/nbm/select.py`로 커밋, 실제 받은 목록과 바이트 동일 (`results/X100_files.txt`); 원래 코드는 규칙에 없는 'txt label이 있는 wav만' 조건을 씀 (label 없는 파일은 trials()에서 어차피 제외라 판정 무관). (5) X66 K2 '효과 없음 (0.05)'은 구간 +0.004 – +0.047로 0 제외 → 원고에 '작은 이득' 표현
- **재scan 결론을 예산과 무관하게 (J15 시스템 M1):** 한 번 scan 에너지가 Cortex-M4 bound 10.5–15.5 J, datapath (sky130) 10.8–14.3 J로 비슷 (X95) → 어떤 예산이든 두 설계의 에너지 제한 재scan 횟수는 같고, 가속의 이득이 지연이라는 결론은 녹음 front end를 예산에 넣어도 그대로. abstract · 결론 · III절 문장을 이 논리로 바꿈 ('하루 약 1회'는 우리 예산에서의 값으로만). 새 숫자 없음
- **서론 '정규화가 block보다 빠르면 무해' 정정 (J15 방법론 minor):** NBM은 모두 T_s = 512 (page의 1/4)를 골랐는데도 page-local 손실 −0.073 (X100), T_s = 512 고정 −0.078 (6/6, X100b) → '빠르면 손실이 작지만 없지는 않다'로
- **Fig. 1 교체 (J15 두 리뷰 공통):** 탐색용 recall 곡선 (y축 1.5까지, 범례가 data를 가림, recency sketch) → 등록 X98 · 독립 NBM에서 기준 대비 차 + 95 % 구간, 등록 예산 10배 표시, 17-value sketch (`host/exp2/fig_j_diff.py`, 수치는 X98c와 같음). y축이 커졌던 원인: ieee_style.place_legend의 head-room 늘리기
- **J16 시스템 리뷰 숫자 확인:** (1) 설계 지침의 'T_s = 512에서 0.015 안'은 X98 T_b = 512의 page j−1 시작 +0.016 때문에 0.016으로 (NBM 문장은 최대 0.014라 그대로). (2) one-page 지연 X80 Q2 0.20 ms 대 X95 · 원고 0.38 ms: X95는 board 측정 one-page cycle (8,951)로 read + 처리, X80 Q2는 긴 질의의 pipeline page당 값 max(read, 처리)를 1 page에 곱한 것 → 원고 값이 맞고 X80 Q2의 one-page 행은 하한. 원고 변경 없음
- **J16 방법론 리뷰 반영 (확인):** (1) X60 call 길이 (energy 정의) 338개 중 17.8 %가 표본 1개, 중앙값 5.3 ms → 길이 추정이 망가짐: '비행 call은 page의 0.06' 전제 삭제, 명제 3 요약을 '얼마나 채우는지 신뢰성 있게 측정 안 됨'으로, 한계에 '18 %가 표본 1개'. (2) FX: 가장 높은 knob에서도 5/6 unit이 예산 초과 → −0.242는 0 쪽 보간이라 bound로 서술. (3) 'run up to 65,536 agreed' → 손실은 같고 block 대 lookback 판정이 달랐음. (4) X82 SoundTrap: 10 s 상자가 page 전체를 덮어 mask가 앞 page로 fallback → 그 unit에서 정보 없음, 문단 축약. (5) abstract 'recover the loss' → 'most of' (NBM T_s ≥ 2,048에서 sketch · page j−1 시작이 −0.05대 남음). 10쪽, abstract 250단어
- **X101 결과 (규칙 0fcb195 뒤 실행, 14:00):** OWN이 X98 page-local을 정확히 재현 (0.200, −0.191; 구현 확인). loss_C = HC − PREV −0.165 (−0.236 – −0.094, 6/6), loss_F = HF − PREV −0.010 (−0.036 – +0.017, 3/6), (loss_C + loss_F) / (OWN − PREV) = 0.99. **판정: 결론 없음** (M1은 loss_F 구간이 ±0.03 안이어야 하는데 하한 −0.036). 해석 (판정과 별개): 손실은 call page에 있고 (page-local 손실의 94 %), page 사이 대비 제거의 기여는 95 % 수준에서 0.036 이하. call 없는 page에 떨어진 경보 비율은 모든 검출기 0.96–0.99로 비슷. 원고 Cause 문단에 추가하고 X82 · X66 문장을 줄여 10쪽
- **X101b 결과 (규칙 70d21d1 뒤 실행, NBM):** OWN이 X100 N1을 정확히 재현 (−0.073). loss_C −0.029 (−0.040 – −0.018, 6/6), loss_F −0.036 (−0.049 – −0.023, 6/6), 합 / (OWN − PREV) = 1.00. **판정: 결론 없음** (M1 실패: loss_F가 ±0.03 밖, M2 실패: 상한 −0.023 > −0.03). **예측 ('loss_F 작음') 틀림**: NBM에서는 annotated onset 없는 page가 손실의 절반 — label 누락 call, page를 넘는 call, page 사이 대비 제거를 이 data로 구분 못 함. 원고: 'call page에 손실'을 BirdVox로 한정하고 NBM 결과를 함께; X81의 'exogeneity is necessary' 삭제 (리뷰 지적: 식별 안 됨); X66 문장 하나 줄임. 10쪽
- **제목 변경 (14:05):** 'Why Page-Level Normalization Fails' → 'Page-Level Normalization Loses Recall'. 기전 시험 (X66 외 X81, X82, X101, X101b)이 BirdVox 밖에서 결론 없음이라 'Why'는 과장 (J15 · J16 리뷰 반복 지적)
- **표 III 각주 (J15 · J16 minor):** one-page 합계 차 12.5 µJ 대 L = 2 읽기 25.1 µJ — X64 합계는 design signal의 matched recall byte에 대한 radio를 포함 (page-local이 byte를 더 보냄, host/exp2/x64.py:45) → 각주에 명시
- **Limitations 정정 (15:10, 새 숫자 없음):** X100 뒤에 남아 있던 낡은 문장 셋 — "registered loss rests on one BirdVox night" (X100도 등록 시험) → BirdVox와 NBM (무작위 file fold); "lookback vs sketch rests on these data alone" (X100c는 NBM에서도 비교) → "two data sets that disagreed"; "evidence for the loss on independent data is descriptive" → "outside BirdVox and NBM". 쪽수 유지를 위해 precision 괄호를 "at most 0.07"로 줄임. 10쪽
- **결론 정정 (15:15, 새 숫자 없음):** 결론에 NBM 재현 (−0.073, 모든 fold) 추가, "lookback이 sketch보다 많이 recall"을 flight call로 한정 (NBM은 구조에 따라 순위가 다름, X100c). 쪽수 유지를 위해 Data and protocol의 괄호 (앞 두 등록 시험의 byte 불일치)를 지움 — 같은 내용이 표 II 각주와 Limitations 마지막 문장에 있음. 10쪽
- **X102 결과 (규칙 7eda8b8 뒤 실행, 15:30):** NBM X100 trial을 녹음 경로 (header IART hash 또는 형식 서명, 29 group) 단위 6 fold로 다시 나눔 (fold당 48–54 trial). **Q1 손실 재현** −0.082 (−0.120 – −0.043, 6/6, p = 0.031; 9개 구조 칸 모두 6/6); **Q2 동등 못 보임** lookback L = 2 −0.030 (−0.060 – −0.001; 옮긴 threshold로는 −0.008). sketch · page j−1 · j−2 · L = 1은 기준의 −0.017 – −0.025 (구간이 0을 포함). 원고 Sec. III에 한 문장, Limitations "random file folds" → "녹음 경로는 나뉘나 site는 아님", supplement ledger 행. 쪽수 유지: X99 고정 threshold 문장, protocol의 중복 문장 (fresh draws), median 문장 줄임. 10쪽
- **X67 탐색 기술 (사후, in-sample; `results/X67_exploratory_insample.md`):** unit마다 검출기별 최적 knob (예산 10배): page-local −0.049 (−0.074 … −0.024), 부호 뒤집기 p = 0.008, 10 unit 중 8개에서 낮고 2개는 바닥에서 같음. L = 1 +0.003, L = 2 +0.001 (−0.009 … +0.011), 거꾸로 시작 −0.037 (p = 0.008), Sp +0.013. 예산 30배도 같은 모양. 원리의 예측과 같은 방향이지만 확인 판정이 아니고, 크기는 BirdVox의 약 1/4이다. 12월 확인 실험은 unit 안에서 시간으로 나눈 held-out 선택 (예: 앞 절반으로 고르고 뒤 절반으로 채점)을 미리 등록하고, 이번에 쓰지 않은 녹음에서 한다
- **원고에서 고칠 것 (J1):** 전력 "spread < 1 mW"는 첫 run에서 틀림 (1.3–1.4 mW), 240 / 240 한 page 질의는 keep-bit bitstream (거꾸로 시작 bitstream에서는 186 / 186), X50 규칙대로 거꾸로 시작은 datapath 정의 (RBh) 수를 쓴다, 그림 2의 "(not built)" 표시, 표 II / III 넘침, 그림 1의 "j ¡ L"

## 2026-11-30 — Q31 거꾸로 시작 (backward-pass start) 구현 [P1/P3/P5/P6, branch tmp]

- **SPEC:** `02` 3.6.3 (page의 raw를 거꾸로 놓고 filter history 0으로 filter, page 통계에서 시작한 Bm, Sd를 거꾸로 갱신한 뒤 앞으로 검출), I1 tau 칸 bit 16 (`RM_TAU_REV`, L = 0일 때만), I2 `RM_CTL` bit17 `REV` (REPLAY_DETECT를 page buffer 끝 word부터 읽고 word 안 두 sample 순서를 바꿈, filter working history 0, event · drop 없음, pass 끝 commit 없음), firmware 순서. QUESTIONS Q31
- **defs:** `RM_TAU_REV` = 0x10000, `ACCEL_RM_REV` = 0x20000 (RM_CTL 18 bit)
- **golden:** `rm_fields`가 REV bit를 빼고 L을 읽고 REV + L > 0을 거부, `rm_rev`; slow (sample마다)와 fast (`_reverse_pages`, `_running_fast(yrev)`) 경로; test 설정 EXTRA 3개 (page 0부터 K = 1283, page 4부터 K = 642, page 0부터 K = 1), HIST 1개
- **test 변경 (interface가 바뀌어서):** "L > RM_L_MAX 거부" 확인이 L = 16을 `16 << 12` (= bit 16)로 썼는데, bit 16이 이제 REV라서 bit 17 (`32 << 12`)로 바꿈. E3 계획의 RUNNING 설정 수 9 → 12. tb의 RM_CTL readback 폭 17 → 18 bit. 새 test `test_running_revstart_definition` (slow = fast, page 혼자 = 요청 안, 독립 계산과 같음, REV + L 거부)
- **RTL:** `rev` pass flag (REPLAY_DETECT && REV), 거꾸로 읽기 주소 (`~rptr`), word 안 sample 교환, ARM 때 w_hist 0, `ev_close` 차단, pass 끝 commit 생략. tb: `rev_pass` (REV 뒤 EVCNT, NSAMP, OPEN, DROP이 그대로인지 확인), 새 경우 10개 → **110/110 PASS**. host test 66/66
- **firmware:** `hw_ctx_t.rev`, `rev_pass` (REV REPLAY_DETECT 뒤 RM_CTL.KEEP), 요청 검사가 REV를 허용하고 REV + L > 0을 거부. check_image 통과
- **평가:** `dets.r2h_revstart_hw` (RBh, datapath 정의의 Q.16 model; golden과 잔차가 같음을 확인). **X50:** datapath 정의 / float RB = 1.002 (0.99–1.01, 같은 recall), 1.005 (선택 knob); page 16부터 채점하면 RBh / stateful 1.043 (0.96–1.13)
- **Vivado build 오류 (board 결과 전에 바로잡음):** 첫 bitstream (16:43)이 Vivado의 자동 incremental synthesis 때문에 Q31 전 RTL의 netlist로 만들어졌다 (routed design에 `rev_reg`, `rm_ctl_reg[17]`이 없음; yosys로 같은 RTL을 합성하면 둘 다 남음). board E3에서 REV 6개가 실패 (page-local과 같은 peak, event 없는 page마다 위치가 한 page씩 밀림 = REV를 무시한 동작). `AUTO_INCREMENTAL_CHECKPOINT 0`으로 다시 build (WNS 1.205 ns, accelerator 4,670 LUT / 3,649 FF / 38 DSP / 1 RAMB36, `hw/vivado/reports_rev/`)하고 routed design에서 두 register를 확인. **E3 280 / 280 bit-exact (REV 6 / 6 포함)**, `results/board_v3/E3_bitexact_rev.csv`. 앞으로 bitstream마다 routed design에서 새 register를 확인한다
- **X52 deviation (결과를 보기 전에 결정):** trial 실행 뒤 분석이 멈췄다. BirdVox trial의 63 % (360개 중 228개; 처음 적은 47 %는 unit03만 본 값)에 call이 없어서, 설계 절차처럼 trial별 비율을 평균하면 recall (call 없는 trial을 0으로 셈)과 rho (정답 byte 0으로 나눔)가 정의되지 않는다. 그래서 held-out unit마다 trial을 모아 (tp 합 / 정답 합, byte 합 / 정답 byte 합, byte 합 / 2n 합) 계산하도록 바꿨다. 검출기 비교 결과는 이 결정 전에 보지 않았다. 나머지 규칙 (선택, 지표, 판정)은 그대로
- **X54 board 전력 (on-board sensor, USB 전류계 없이):** XADC를 FPGA_TOP에 넣음 (SoC와 무관, E3 280 / 280). instance 없이 JTAG로만 읽으면 auxiliary 입력이 연결되지 않아 값이 일정했다 (측정 전 시험에서 발견). 결과: FPGA core 전력이 idle (core가 counter를 도는 상태) 대비 page-local +26.1 mW (3.15 uJ / page), 거꾸로 시작 +29.6 mW (4.20 uJ), L = 2 3 slot +25.3 mW (3.18 uJ / 요청 page), PACT +16.4 mW (2.80 uJ). 주의: idle 자체가 활동 상태라 firmware PACT는 idle보다 34 mW 낮다; core가 accelerator를 poll만 하는 기준 phase를 넣어 다시 잼 (X54b): poll 227.1 mW로 idle (227.6)과 거의 같고, page-local 3.27, 거꾸로 시작 4.56, L = 2 slot 3.38 uJ / page. 두 run에서 거꾸로 pass의 추가분 1.05–1.29 uJ
- **X48 보고 확장 (리뷰 O 뒤, 같은 run):** 미리 정한 1차 지표 (선택 knob의 byte)와 2차 지표 (byte 예산 2배의 held-out recall)를 모든 묶음에 추가. 선택 knob: page-local 1.24 (0.99–1.54), K = 3 재시작 1.11 (1.00–1.22), 첫 block L = 2 1.06 (1.00–1.11), L = 2 1.04 (0.98–1.10). 2차 지표는 검출기를 구분하지 못함 (page-local −0.002, −0.029 … +0.024)
- **build 오류 (결과 전에 바로잡음):** `hw/sw/Makefile`의 program `.c → .s` 규칙이 `isp_hw.h`에 의존하지 않아서, `hw_ctx_t`에 `rev`를 넣은 뒤 `rm_check_flash.s`가 옛 struct 배치로 남았다. 첫 SoC 시험에서 event가 0개 (nev를 다른 offset에서 읽음). Q31 전 program으로 bit-exact (56/56)를 확인해 원인을 좁히고, header 의존을 Makefile에 넣고 깨끗이 다시 build. 잘못된 smoke 결과 파일은 지움. 다시 build한 뒤 RUNNING / REV 모두 56/56 bit-exact

## 2026-11-30 — 리뷰 O (v4.5, 62289d8)와 방향 전환: 4쪽 ESL → 긴 형식 SCI Q1 journal [P6, branch tmp]

- **리뷰 O:** HW 2 / 8 / 38 / 52, 방법론 1 / 9 / 50 / 40. 두 리뷰어 모두 soundness는 인정, significance에서 막음 (plateau 확인)
- **사용자 결정 (11/30 16:05):** "4쪽 말고 long venue로 해서 SCI Q1 도전". 원고 작업은 `paper/journal/`로 옮긴다
- **`paper/esl_v4`는 v4.5 (62289d8)로 동결.** 리뷰 O가 찾은 v4.5의 오류는 journal 원고에서 고친다:
  - X49를 "확인"으로 쓴 것: 판정 C1은 규칙상 확인이지만 page-local도 같은 기준을 통과해서 검출기를 구분하지 못한 시험이다. "unseen data에 비용이 없다"는 C2 "결론 없음"보다 넓다
  - "budget recall 0.02 안": Spike-pos에서 L = 2가 0.021 높음 (기준은 한쪽 방향); "0.012 안"은 0.013
  - X49의 spike 두 set은 같은 20개 recording의 부호만 바꾼 것이고, X1b / X23에서 이미 썼다 (원고에 없었음)
  - "electrode noise, fold마다 knob을 고르면 1.46배": 결과 파일이 없던 수 (page 0부터 채점한 임시 계산). 사후 진단으로 X47 결과에 추가 (page 16부터 1.43배)
  - 선택 knob (1차 지표)에서 L = 2 1.04 (0.98–1.10), K = 3 재시작 1.11 (1.00–1.22), 첫 block 시작 L = 2 1.06 (1.00–1.11)을 본문에 안 씀; 2차 지표 (budget recall)를 설계 signal에 안 씀
  - supplement의 break-even 표가 v4.3 기준 (40 / 67 nJ/bit)으로 남음 (본문은 29 / 46)
  - 에너지 순위가 채점 구간에 달림 (page 0부터면 거꾸로 시작이 모든 radio에서 가장 쌈)을 안 씀; 규칙 없이 계산한 bootstrap (L = 2 e* 17–90 nJ/bit)을 빼서 BLE 순위의 불확실성이 안 보임
  - 3 slot의 선행 연구 (sliding-window aggregation의 partial state) 인용 없음

## 2026-11-30 — 리뷰 N (v4.3, 66460b9)과 X47 [P6, branch tmp]

- **리뷰 N:** HW 2 / 8 / 42 / 48, 방법론 2 / 10 / 55 / 33 (major revision 권고). 두 리뷰어의 공통 1순위: "수렴한 기준"이 각 trial의 page 0에서 차갑게 시작해서 채점 구간의 앞 page가 수렴 전이다
- **X47 (결과 전에 규칙, ec0cd60):** 모든 검출기를 trial 전체에서 돌리고 page W (4, 16) 이후만 채점. 같은 recall 0.95, 7 signal: page-local 1.14 → 1.21 (W = 4) → 1.20 (0.98–1.48, W = 16), L = 2 1.00 → 1.01 → 0.99 (0.96–1.02), 거꾸로 시작 (RB) 1.00 → 1.06 → 1.04 (0.96–1.13). page당 false alarm (선택 knob, signal 평균): page-local 1.46 → 1.94배. 원고의 기준을 W = 16으로 바꾼다 (사후, 탐색으로 표시)
- **실행 중 수정:** 채점 구간을 읽는 index 오류 (`VARIANT[5:]` → `[4:]`)로 첫 실행이 시작하자마자 멈춤, 고쳐서 다시 실행 (결과 전). 고정 문턱 D0와 golden 확인도 같은 구간으로 자름
- **에너지:** 같은 recall의 한 page 질의 에너지를 결과 파일 (X47 끝 절)에 두었다. v4.3의 "LoRa 12 % (matched recall)"는 결과 파일에 없던 수로, 이제 X47 표에서 가져온다. X36의 bootstrap 구간은 규칙 없이 계산했음을 supplement deviation에 공개
- **기록:** X45 결과 파일에 실행 경로 (3 slot / keep bit)를 적음 (f1eb066)
- **X48 (규칙 04b9f22):** 그림 묶음을 page 16부터 채점. 원고 v4.4 (28039f0)가 이 byte를 그림 2–3, 에너지, batch / scan에 쓴다
- **X49 (확인용, 판정 규칙 b951cd3):** unseen set (SVDB 78 record, simulated spike 4 family × 5 noise × 2 극성)에 바꾸지 않은 절차. C1 (L = 2 = stateful) **확인** (SVDB byte 비 1.001; budget recall은 세 set 모두 0.02 안, spike에서는 L = 2가 가장 높음), C2 (page-local 비용) **결론 없음** (byte는 SVDB에서만 비교 가능, 1.001; spike는 어느 검출기도 recall 0.95에 못 닿고 budget recall 차이 0.012 이하). 분석 code가 어떤 target에서도 선택이 없는 (검출기, signal)에서 멈춰서, 규칙대로 "도달 못 함"으로 처리하도록 고쳐 저장된 curve로 분석만 다시 실행 (trial 실행은 그대로)

## 리뷰 M (v4.2, 5f45679)과 X46 — 2026-11-30 14:55 (HJJ, branch `tmp`)

- **리뷰 M:** HW 2 / 10 / 40 / 48, 방법론 1 / 6 / 43 / 50 (L: 47 / 40 reject) → plateau. 핵심: page-local 비용이 유의하지 않고 electrode noise 하나에서 옴, 자연 event 근거는 창 길이 STA/LTA (구조상 L = 1이면 회복) 또는 효과 없음 (HW가 실행하는 running mean), 새로움 (warm-up은 표준), 보고 오류 (17.8은 read 수, keep 경로 cycle은 history 없이, 274 run은 KEEP 경로, "20–320" 두 구간 합침, Fig. 3 "1.7배"는 L = 4에서 틀림, "one pass per page")
- **X46a (읽기 없는 시작):** 버퍼의 page를 거꾸로 한 번 돌려 시작값을 얻는 page-local running mean이 같은 held-out recall에서 stateful 대비 1.002 (0.94–1.07), L = 2 (1.003)와 같다 → recursive 검출기에서 page-local 비용은 시작 상태에서 오고, 추가 read 없이 없앨 수 있다. 창 길이 검출기 (STA/LTA)는 실제 과거 data가 필요. HW에는 없음 (거꾸로 replay하려면 filter 출력 저장 필요)
- **X46b:** SNR 3에서 page-local 1.21 (0.86–1.71), L = 1 / 2 1.00; SNR 8에서 page-local 1.02. shared knob recall: page-local 0.826, stateful 0.873, L = 1 0.877, L = 2 0.852
- X37 분해에 하나씩의 효과와 상호작용 추가: baseline만 1.023, scale만 1.032, 상호작용 1.081 (electrode noise 1.56)

## X45 결과와 v4.2 — 2026-11-30 14:00 (HJJ, branch `tmp`)

- X45a RTL: 3 slot 경로 L = 1 / 2 74 / 74 trial bit-exact (23,729 / 23,826 event, KEEP 경로와 같음), KEEP 경로 한 page 요청 = 전체 요청 4,606 / 4,606 page (각 L)
- Vivado: accelerator 4,862 LUT / 3,649 FF / 38 DSP / 1 BRAM (slot 2개 추가 +1,353 LUT, +277 FF, DSP 없음), WNS 0.763 ns, 57 mW
- X45b board: E3 274 / 274, L = 1 / 2 74 / 74 trial bit-exact (24,110 / 24,208 event), 4,678 / 4,678 page (각 L). X45c: 32 page 연속 질의의 page당 cycle L = 0 6,074, 3 slot L = 1 / 2 6,314 / 6,502, KEEP 6,314 → 7,358 / 13,477. X45 판정 모두 통과
- firmware: 한 page 요청은 KEEP 경로 (pass가 적음), 여러 page 요청 + history flag + L ≤ 2는 3 slot 경로
- v4.2: datapath 절을 3 slot으로, read model 문장, Table II (자원, 32 page 질의 cycle), batch / scan 에너지 (3 slot: BLE batch L = 1 77.6 vs 82.1, scan L = 2 69.8 vs 78.2 µJ), 검증 문단, 한계 ("L ≤ 2"), Fig. 1 (slot), Fig. 3 label 정렬

## staggered lookback: RM state 3 slot (Q30) — 2026-11-30 12:30 (HJJ, branch `tmp`; 공통 SPEC / defs 변경, LJH 확인 필요)

- `02` 3.6.2: history flag가 있는 연속 요청을 L ≤ 2로 한 run에 처리 (page k에서 slot (k − s) mod 3을 page 통계로 시작, page max(s, k − L)에서 시작한 slot이 page k를 답함). 3.6.1과 bit 단위로 같은 답, read는 q + L (+ history 1), page마다 pass 3회
- I2 `RM_CTL` bits[13:12] LOAD, [15:14] OUT, bit16 MULTI (register 17 bit); state load는 DETECT ARM에서만, 갱신은 DETECT pass에서만 (기존 mode 결과는 같음). defs `RM_SLOTS`, `ACCEL_RM_LOAD_LSB`, `ACCEL_RM_OUT_LSB`, `ACCEL_RM_MULTI`
- RTL: Bm / Sd와 R1–R3을 slot마다 (generate), OUT slot의 d / Sd만 R4로. tb: misc의 RM_CTL 폭 기대값을 상수에서 (12 → 17 bit, interface 변경 때문), 새 multi case (L = 2, 1, drop + misc), golden HIST_SETTINGS (history = True expected, 이름 끝 H)
- firmware: `hw_detect_range_staggered` (나눗셈 없이 slot 순환), `run_hw`는 history flag와 L ≤ 2이면 이 경로, 아니면 KEEP 경로. `rm_check_flash`: 전체 요청 = 3 slot, 한 page = KEEP (두 경로 교차 확인)
- X36 비용 model에 3 slot datapath 추가 (사후: read = 구간 합집합, 처리 = page마다 1회)

## 리뷰 L (v4, 1ef9c51)과 X41–X44 — 2026-11-30 12:15 (HJJ, branch `tmp`)

- **리뷰 L:** HW 1 / 8 / 44 / 47, 방법론 2 / 8 / 50 / 40 (K: 53 / 53 reject → 47 / 40). 공통: 실현 held-out recall이 달라 byte 비교가 공정하지 않음, page-local 비용은 주입 신호에서만, 기준 stateful이 차갑게 시작, 에너지 손익분기에 불확실성 없음 (기하평균, 지진 batch에 7 signal byte), seed 구간의 가짜 반복, "match / as many" 동등 표현, HW 기여가 얇음 (keep bit = mux 하나)
- **X41 (같은 held-out recall 0.95):** L = 2 / stateful 1.003 (0.97–1.04), L = 0 1.138 (0.91–1.43), L = 1 1.008, K3 1.040. 선택 R = 0.95의 실현 recall: L = 2 0.939, 나머지 0.945–0.948
- **X42 (같은 시작의 기준):** page 통계로 시작한 stateful 11.79 %; L = 2 / 기준 0.998 (0.97–1.03), 같은 recall에서 0.962 (0.88–1.05); L = 0 1.155 (0.96–1.39)
- **X43 (자연 지진, 1–9 Hz, 64 count gain):** STA/LTA page-local은 stateful보다 recall −0.014 (±20, 2×; 6 station 모두 음수), −0.025 (±64, 2×); lookback L = 1, 2는 +0.004 / +0.001 (모든 station ≥ 0)으로 회복. running mean은 page-local도 손실 없음
- **X44 (쓰기 때 sketch 시작):** 자기 page sketch 13.87 %, 앞 page sketch 13.55 % — L = 0 (13.61 %)과 같고 L = 1 (12.05 %)에 못 미침: 이득은 앞 page를 실제로 지나가는 데서 옴
- X40 per background 구간: L = 0 1.213 (0.95–1.56), L = 2 0.989 (0.95–1.03). X36: 손익분기 L = 2 기하 40 / 산술 67 nJ/bit, bootstrap 20–237 / 33–323

## X38 RTL, X39, X40 결과와 v4 원고 — 2026-11-30 11:40 (HJJ, branch `tmp`)

- X38a RTL: L = 1 74 / 74 trial bit-exact (23,729 event), L = 2 74 / 74 (23,826); 한 page 요청 = 전체 요청 4,606 / 4,606 page (각 L). board L = 1도 74 / 74 (24,110 event), 4,678 / 4,678. X38 판정 모두 통과
- X39 주기적 재시작 (K = 2 / 3 / 5): 12.89 / 12.68 / 12.60 % of raw (stateful 대비 1.06–1.08), 같은 평균 read의 sliding lookback보다 나쁨 (재시작 직후 page에 history가 없음). 에너지: 한 page 질의에서는 최소가 아니고, 구현된 4 KB buffer에서 BLE의 batch / scan은 최소 (79.9 / 73.4 µJ vs page-local 82.1 / 78.2)
- X36 갱신: 한 page 질의 workload를 page 위치 60개 평균으로 (기존 family 값은 같음), "구현된 buffer만"의 최소 행 추가. 구현된 buffer에서는 64 page scan + 802.15.4에서 stateful 수렴이 1 % 차로 최소 (원고 문장 수정)
- X40 seed 반복 (injection 5 signal, seed 0–2): L = 2 / stateful 0.989 (0.97–1.01, signal × seed 15쌍), L = 0 1.213 (1.09–1.35), L = 1 1.036, K3 1.095
- v4 원고 (`paper/esl_v4/`): bounded lookback으로 re-framing, 4쪽 (본문 약 2,200 단어), 그림 3, supplement 20쪽; deck S07을 lookback 결과로 바꾸고 이전 표는 backup B11; `make -C slides/final` 점검에 v4 추가 (C2, C7, C8)

## X38 board 결과 — 2026-11-30 10:40 (HJJ, branch `tmp`)

- Vivado (keep bit 포함): accelerator 3,509 LUT / 3,372 FF / 38 DSP / 1 BRAM, WNS 1.762 ns, 45 mW (keep bit 비용 없음)
- board: E3 274 / 274 (lookback 10 run 포함), X38b L = 2 74 / 74 trial bit-exact (24,208 event), 4,678 / 4,678 page 일치, X38c 한 page 질의 8,943 / 12,723 / 16,419 / 23,811 cycle (L = 0 / 1 / 2 / 4), 240 / 240 bit-exact. X38 판정 (board 부분) 통과
- R4 전력 program board 확인 (전류계 없이 phase 출력만)

## RUNNING lookback L (RM_CTL.KEEP, Q29) — 2026-11-30 10:00 (HJJ, branch `tmp`; 공통 SPEC / defs 변경, LJH 확인 필요)

- `02` 3.6.1: tau 칸 bits[15:12] = L. L > 0이면 page a의 답을 page s = max(0, a − L)에서 page 통계로 시작해 a까지 이어 간 run에서 얻는다 (pages s … a − 1의 event와 drop은 버림, pos는 요청 기준). L = 0은 그대로
- I1 tau 칸, I2 `RM_CTL` bit1 `KEEP` (ARM이 Bm, Sd를 다시 싣지 않음), firmware 순서 (page마다 RESET → history → page s 통계 → page s + 1 … a는 KEEP + DETECT만). defs `ACCEL_RM_KEEP`, `RM_TAU_L_LSB`, `RM_L_MAX`
- golden: `rm_fields`, `_lookback_slow` (한 sample씩, 기준), `_running_lookback_fast`; EXTRA_SETTINGS에 lookback 5개 (E3 RUNNING 4 → 9; test_proto 개수 갱신은 계획 변경 때문). host test 65 PASS (새 test: slow = fast, 요청 형태 무관, L = 15 = KEEP 한 run)
- RTL: ARM의 Bm / Sd load 조건 (`rm_keep`). accel tb 86 / 86 (새 10개: L = 15 from page 0 = KEEP 한 run, drop 경로, misc)
- firmware: `hw_detect_page_lookback`, `run_hw` lookback 경로, mode 검사에 L bit 허용. SoC program `rm_check_flash`에 lookback, 새 `power_loop` (R4 전력 측정 phase)
- X38 규칙 (검증, 결과 전), RTL smoke test 1 trial: 445 event bit-exact, 63 / 63 page 일치

## X36 / X37 결과 — 2026-11-30 10:40 (HJJ, branch `tmp`, 탐색용)

- **X37 분해 (recall 0.95의 byte, 7 signal 기하평균):** event를 page 단위로 끊는 것은 비용 0 (D2p / D2 = 1.000). baseline 재시작 1.063 (0.94–1.20), scale 재시작 1.073 (0.99–1.17); 비용은 Noise+inj (1.74, baseline 쪽 1.42), Audio (1.28), EEG (1.09, scale 쪽)에 몰린다
- **X37 lookback family (datapath keep bit과 같은 정의):** L = 0 13.61 %, L = 1 12.05 %, L = 2 11.76 %, L = 4 11.83 %, stateful exact 11.93 %. stateful / G2 = 1.015 (0.99–1.04): 2 page lookback이 stateful 정확도와 같다. 정수 HW model (GH1, GH2) = float (차이 ≤ 0.022 %p). X35의 첫 block 시작 (F_L)보다 page 통계 시작이 낫다 (F2 12.13 %)
- **X36 에너지 (요청 page당, X15 / X30 model):** 한 page 질의는 local과 BLE (14.4 nJ/bit)에서 page-local이 가장 작고, 802.15.4 (209 nJ/bit)와 LoRa에서는 L = 2 lookback이 가장 작다. page-local 대비 손익분기 무선 비용 e*: L = 1 24, L = 2 40, L = 4 84 nJ/bit (signal별 L = 2: 18–249), stateful exact 258–736 nJ/bit. batch / scan은 (L + 1) page buffer가 있으면 BLE에서도 L = 1–2가 가장 작다 (X30 batch: 78.3 vs 82.1 µJ). 12개 경우 어디서도 stateful read-back이 가장 작지 않다

## X36 / X37 규칙 (결과 전) — 2026-11-30 09:50 (HJJ, branch `tmp`, 자동 진행 연장 09:30–22:00)

- X37: page-local 비용 분해 (event 단위, baseline 재시작, scale 재시작; D2 / D2p / HB / HS / R2w)와 datapath keep bit과 같은 정의의 lookback G_L (L = 1, 2, 4), 정수 GH1 / GH2
- X36: page-local / 고정 lookback / stateful exact 중 요청 page당 에너지가 가장 작은 family를 query 형태 (한 page, X30 batch, 64 page scan)와 무선 비용 (local, BLE, 802.15.4, LoRa)별로. 탐색용, 판정 없음

## X35 (탐색) — 2026-11-30 07:30 (HJJ, branch `tmp`)

- 고정 warm-up running mean (page마다 앞 L page에서 새로 시작, 결정적): recall 0.95의 byte L = 1: 12.61 %, L = 2: 12.13 %, L = 4: 12.04 % (stateful 11.93 %, page-restarted 13.61 %). 1–2 page lookback이 stateful 정확도의 대부분을 되찾는다 → re-framing (bounded lookback) 재료. 논문에는 아직 넣지 않음

## 리뷰 K와 마지막 수정 — 2026-11-30 07:20 (HJJ, branch `tmp`)

- **리뷰 K (frontier 반영본 5e4c453):** 1/6/40/53, 1/6/40/53 → 자동 revision loop 종료 (plateau). 공통: 비용 구간이 0을 포함, 에너지 실측 없음, 고정 warm-up 비교 없음, significance
- **수정:** 지진 문장의 부호 (다시 시작하면 recall이 최대 0.002 낮고 최대 0.019 높음), 결론에 구간이 0을 포함함을 명시, warm-up 선택 수 (byte budget 31 / 74, recall 0.95 65 / 74 중 55가 Ts 2,048) → X34 결과 파일과 Table S43, Table II core energy를 active / polling 둘 다, batch는 기록 page의 63 %, "같은 검출기 계열 순위", Table S1 참조

## X32–X34와 리뷰 I, J — 2026-11-30 (HJJ, branch `tmp`)

- **리뷰 I:** 1/6/38/55, 1/6/43/50; **리뷰 J (X32 반영본):** 2/8/40/50, 1/7/40/52 → 정체, 공통 요구는 re-framing (정확도와 warm-up의 trade-off, 고정 warm-up 비교, characterization 표현)
- **X32:** 정확도를 낸 running mean 설정의 warm-up: Ts 512 → L 2 (100 %는 4), Ts 2,048 → 8 (16), Ts 8,192 → 32 이상. byte budget 선택의 31 / 74, recall 0.95 선택의 65 / 74가 긴 시간 상수. 한 page 질의 절감 56–96 % (무선 없음)
- **X33:** 지진 채점 민감도. 계획된 보조 허용 ±64 sample을 계산하지 않았었음 + pick 없는 구간이 recall 0으로 들어감 → ±64, 빈 구간 제외에서 recall 0.40–0.56, 순위 같음, page-local STA/LTA 최대 0.025
- **X34:** 정확도–warm-up frontier. stateful을 Ts ≤ 512 (L 2–4)로 제한하면 page-local의 byte 추가 4.5 % (0.83–1.31배), Ts ≤ 2,048이면 12.9 %, 제한 없으면 14.1 % → 논문의 핵심 문장을 이 trade-off로
- 논문: "pre-registered" 표현을 "fixed in advance"로, characterization임을 한계에 명시, Table II 행 이름 (both modes)

## X31 결과와 숫자 대조 — 2026-11-30 (HJJ, branch `tmp`)

- **X31a:** HW 정수 PACT = float PACT on 설계 signal (per-signal held-out recall 0.944 = 0.944; bytes at R95 0.1 % 안)
- **X31b:** 최종 bitstream에서 X25 재실행: 74 / 74 trial bit-exact, 4,678 / 4,678 page
- **숫자 대조 (179개, 독립 agent):** 불일치 3 (running mean 지진 이득 0.005–0.011, Table II firmware 행을 한 run으로, FPGA energy 기준), 출처 없음 2 (구간 → X21 16절, SPI 속도 → supplement), 표현 15, Table S1 6행 → 모두 고침
- **리뷰 H (새 리뷰어):** 2/8/48/42, 1/7/47/45 → plateau. 핵심은 significance

## X29 / X30 결과와 계수 합 — 2026-11-30 (HJJ, branch `tmp`)

- **X29a (gain 잡음 약 64 count, clip 0.12–0.31 %):** recall은 여전히 낮음 (ρ ≤ 2에서 0.26–0.35) → 양자화 산물 아님. page-locality 짝 차이 −0.018 … 0.013 (두 척도, 두 예산). STA/LTA 0.472 (ρ ≤ 3) > running mean 0.360 > PACT 0.340. HW 정수 PACT 0.338 = float 0.340, HW RUNNING 0.370 = float 0.371
- **X29b:** 원래 척도 (잡음 약 1 count)에서 HW 정수 PACT는 k ≤ 6에서 ρ ≤ 4를 못 맞춤 (k = 6에서 ρ 5.75) → 논문에 "integer PACT meets no byte budget" 명시
- **계수 합 위반 발견:** 지진 band-pass의 Q1.15 반올림이 Σ|h| = 32,768–32,770 (I1 SETCOEF 한도 32,767 초과; firmware라면 BAD_PARAM). X26 결과에는 영향 0.01 % 수준 (재실행 안 함, 공개). X29는 가장 큰 tap을 1씩 줄여 한도 안 (`x26.q15(safe=True)`)
- **X30:** 실제 pick 시각 batch (1시간): read 8,433 → 5,942 (+ history 1,706), flash + core 에너지 −23 % (history 저장 −30 %)

## v3: RUNNING threshold keeps 8 fraction bits of the scale (X28b) — 2026-11-30 (HJJ, branch `tmp`)

- **왜:** X28 자연 지진 평가에서 첫 정의 (tau = (K · (Sd >> 16)) >> 8)가 어떤 byte 예산도 못 맞춤. 20 Hz 지진 기록은 잡음이 약 1 count라 정수로 내린 scale이 0 또는 1이 됨. 결과를 본 뒤의 설계 수정 (공개)
- **무엇:** `02` 3.6 tau[n] = (K · (Sd >> 8)) >> 16. RTL R4 stage만 (16 × 24 bit 곱, DSP 1개 그대로), golden, vectors, tb. CSR / firmware 그대로
- **PACT:** `tau_from_sum`도 평균을 정수 count로 내림 (P03 ADAPTIVE와 공유라 바꾸지 않음). 논문 한계에 적음; 평가의 PACT는 floating point
- **재검증 (X28b 규칙대로):** 정확도 R2h = R2w (설계 signal 0.950, shared 0.826), 지진 0.325 vs 0.321; accel tb RUNNING 통과 (misc의 POP 검사는 FIFO read pointer로 정확히); RTL 74 / 74 trial (23,251 event), 4,606 / 4,606 page; board E3 264 / 264, X28 74 / 74 (23,624 event), 4,678 / 4,678 page, E10 2,997 / 8,569; Vivado 3,535 LUT / 3,375 FF / 38 DSP, WNS 1.600 ns, 45 mW

## v3: accelerator RUNNING mode (page-restarted running mean) — 2026-11-30 (HJJ, branch `tmp`, LJH 합의 전: Q28)

- **왜:** 새 리뷰어 2명 (이력 모름)이 "board에서 검증한 datapath는 PACT를 구현하지만 논문의 결과는 page-restarted running mean이 같거나 낫다"를 가장 큰 약점으로 지적. 사용자 결정으로 HW에 추가
- **무엇:** `02` 3.6 (Q.16 고정소수점, 갱신 뒤 비교 = 평가의 R2w 순서), I1 mode 3 (tau 칸 = sb | ss << 8, HW_ISP만), I2 `RM_CTL` / `RM_K` / `RM_B0` / `RM_S0` (0x24–0x30, RESET 0), 상수 `RM_FRAC_BITS`, `RM_SHIFT_MAX`, `RM_TAU_SS_LSB`. RTL은 S3와 S4 사이에 4 stage (baseline loop, 잔차, scale loop, threshold 곱셈) — 다른 mode는 같은 값을 4 clock 늦게 받는다 (DONE latency 4 → 8, 한도 32). page 통계는 기존 BSUM / LSUM / LOC table을 그대로 씀 (firmware가 L_1 = m)
- **결과 (X28, 규칙 a380c84 다음 d516d75에서 먼저 고정):** 정확도 R2h = R2w (per-signal 0.951 vs 0.950, shared 0.826 vs 0.826). accel tb 76 / 76 (RUNNING 20개 포함; misc의 "POP during BUSY" 검사는 DETECT pass 중 push가 두 읽기 사이에 끼는 race가 있어 push 수를 세는 정확한 비교로 고침 — stage 추가로 드러남). Vivado: accelerator 3,533 LUT / 3,375 FF / 38 DSP / 1 RAMB36 (+830 / +421 / +2), WNS 1.477 ns, vectorless 45 mW. board E3 264 / 264 bit-exact (네 mode)
- **test 수정:** `test_e3_plan_covers_all_expected_settings`는 RUNNING이 HW만이라 계획 수가 바뀜 (I1 변경을 반영)

## board, RTL, 자연 event 결과 — 2026-11-30 (HJJ, branch `tmp`)

- **Vivado 2024.2 (이 PC, /tools/Xilinx):** page-local datapath accelerator 2,703 LUT / 2,954 FF / 36 DSP / 1 RAMB36, 50 MHz WNS 0.864 ns, vectorless 35 mW (chip 0.372 W). `hw/vivado/reports/`. build는 공백 / 한글 경로를 피해 ~/pact_build 복사본에서
- **board (Arty A7-100T, openFPGALoader):** page_agree 8 / 8, E11 64 / 64 (STAT, NONSTAT, HW / SW), E3 768 / 768 bit-exact, E10 compute 2,975 / awake 8,547 cycle / page (sim 1 % 안), X25 평가 trial 74개 bit-exact + 4,678 / 4,678 page 일치. `results/board_v3/`. board는 USB hub를 거치면 FTDI가 끊긴다 (뒷면 포트 직결)
- **X24 (RTL):** 평가 trial 209개, 13,111 / 13,111 page 일치 (history 없으면 27 % 다름). tb_soc_console `+FLASH=` backdoor, `hw/sw/page_agree_flash.c`
- **X26 / X26b (자연 지진 P파, 6 관측소, 9,891 pick):** page-restarted running mean 0.321 vs running mean 0.316 (ρ ≤ 2, 1–9 Hz), PACT 0.271 vs STA/LTA 0.330 → 규칙대로 "PACT 0.06 낮음"; ρ ≤ 3에서 STA/LTA 0.502. 2–9 / 3–9 Hz에서 PACT와 centred MAD는 k ≤ 6 안에서 ρ ≤ 2를 못 맞춤
- **X26c (X26을 본 뒤 추가, 규칙 먼저):** page-reset STA/LTA 0.490 vs STA/LTA 0.502 (ρ ≤ 3) → "STA/LTA도 page-local 비용이 작다" (판정 기준 −0.02 안)
- 논문: 기여와 초록을 "page-locality 자체의 비용은 작고 (설계 signal ≤ 0.007, 자연 지진 ≤ 0.012), 나머지는 추정기가 정한다"로

## v3: 요청 시작 filter history (`ACCEL_HIST`, `DETECT_FLAG_HISTORY`) — 2026-11-30 (HJJ, branch `tmp`, LJH 합의 전: Q27)

- **왜:** 2차 리뷰 (R-emb N3)와 자체 점검에서, RTL이 요청 시작마다 filter history를 0으로 두어 page 하나만 요청한 답이 history 없는 답 (전체 log와 17.8 % page 다름)이었다. 논문의 exactness 주장을 RTL에서 성립시키려면 H read가 HW에 있어야 한다
- **무엇:** 공통 상수 `ACCEL_HIST0` (0xE0), `ACCEL_HIST_WORDS` (8), `DETECT_FLAG_HISTORY` (0x80) 추가, 생성 파일 재생성. RTL `isp_accel.v`: HIST CSR 쓰기 / 읽기 (확정 history `c_hist`에 직접, BUSY 중 무시, RESET 0). firmware: `hw_read_history`, `hw_set_history`, `main.c` mode byte bit 7. SW: history flag면 page start − 1을 읽어 `sw_carry`. golden: `history=True`. I1, I2, 02-algorithm 문서 갱신
- **검증 (board 없음):** host test 63 PASS (새 test: history flag 한 page = 전체 요청 page, slow = fast), `run_tb_isp_accel.sh` 56 / 56 (misc에 HIST reset / 쓰기 / 읽기 / RESET 검사 추가), `run_tb_dmac_isp.sh` 22 / 22, `hw/sim/verilator/run.sh` ALL SoC-LEVEL TESTS PASSED, 새 `hw/sw/page_agree.c` RESULT: PASS (HW 8 / 8, SW 8 / 8, history 없으면 4 / 7 다름)
- flag 없는 요청은 이전과 같다 (기존 vector, board 결과와 호환)

## 수정 round 1 결과 — 2026-11-29 (HJJ, branch `tmp`; 사용자 결정: 기여 = characterization, energy는 부차, 범위 좁힘 + SVDB 분석, board는 월요일)

- **X18 (규칙 먼저):** page마다 초기화한 baseline (R2–R6). 판정 기준 (shared knob ρ ≤ 2 평균): PACT 0.874, 가장 좋은 R (CA-CFAR) 0.826 → "PACT ≥ R + 0.02" 해당 → 추정기의 근거로 쓴다. per-signal knob에서는 R 검출기가 PACT보다 0.007–0.010 낮고 (cluster bootstrap), bytes@R95도 PACT 14.2 % vs R 15.3–17.1 %. `X2_report_pagereset.md`
- **X19:** bit-exact 기준 model로 13,318 / 13,318 page 일치, 자체 검사 209 / 209. `X19_golden_agreement.md`
- **X20:** MIT-BIH 44 record (114는 channel 1). k = 4: Se 98.88 / +P 99.44 % (PT 99.38 / 99.70), k = 2.5: 99.70 / 98.68. post hoc host merge: k = 4 +P 99.87 %. 출력 bytes 46 % of raw (PT 1.41 %). `X5_report_paged44.md`
- **X21 (기존 파일, 미리 정했던 분석):** bytes@R95 기하평균 running mean 11.9 vs PACT 14.2 %; signal 같은 무게 차이 running mean − PACT = +0.014 [+0.008, +0.020], TOST ±0.02 안 (동등); 감도 run에서 SNR 3 / 4와 seed 2는 running mean이 유의하게 좋음; held-out ρ는 shared knob에서 EEG 2.97–4.39; page 일치 group 평균 running mean 15.3 %, STA/LTA 71.8 % (pooled 19.9 / 80.4). `X21_reanalysis.md`
- **X1b 진단 (post hoc):** SVDB 실패는 박동 밀도와 함께 커진다 (PACT / running mean 0.94 → 0.38, MAD 0.99 → 0.82): 평균 절대 잔차 scale이 빽빽한 event에 커진다. `X1b_diagnostic.md`
- **X15d (post hoc):** firmware에서는 page-locality 절감이 50–79 µJ / query (가속기 19.8), FMAC급 FIR unit 뒤 firmware 통계 12.5–16.9 µJ / page vs 가속기 0.47 (+ASIC 0.14–0.68), 고정 비용 0 / 20 / 100 µJ에서 BLE 절감 16.7 / 14.3 / 9.1 %, 누설 1 µW = 하루 86.4 mJ (power gating 필요). `X15d_posthoc.md`
- **T2:** 버퍼 설계 cycle을 깨끗한 build (commit 1cd84ea)로 다시 재서 기록: 8,601 / 2,998 (이전에는 결과 파일에 없었음)

## 수정 round 준비 (post hoc 추정) — 2026-11-29 (HJJ, branch `tmp`)

- `results/T3_estimates.md` (결과 뒤 추가, 추정값): Cortex-M4 firmware 121–268 k cycle / page (19–42 µJ, compile한 핫 루프 명령 수 + stall 범위, cycle-accurate simulator 없음), accelerator ASIC 동적 energy 0.02–0.2 µJ / page (160 k gate 환산, 동작률 0.1–0.2, toggle당 0.5–2 fJ 가정), 손익분기 (360 Hz ECG node에서 1-page query 하루 약 350번이 하루 flash 쓰기 energy의 1 %). 논문 Table II, 4절, slide S05b에 "est."로 표기
- 관련 연구 갱신 (`tmp/me/paper/1129-related-recent.md`): Biscuit, YourSQL, TS-CSD, SBITS / EmbedDB, 검출 회로. Table I에 행 2개 추가와 열 정의 각주
- 그림 색: Origin 원색 → Paul Tol muted (사용자 요청), 색각 이상 구분 ΔE ≥ 9.5. 숫자 변화 없음
- 수정 반복 루프 규칙 (`tmp/me/paper/1129-revision-loop.md`)은 첫 리뷰 전에 정함

## X16 / X17 결과 반영 — 2026-11-29 (HJJ, branch `tmp`)

- X16 (signal별 domain 검출기): home signal에서 PACT를 넘지 못함 (`results/X16_summary.md`), 미리 정한 보고 기준 (0.05 이상) 해당 없음
- X17 (page 단위 event로 재측정): PACT shared-knob recall 0.874 그대로 (|Δ| = 0 ≤ 0.01 → "영향 없음" 한 줄). MIT-BIH: 민감도 그대로, 양성 예측도 99.34 → 98.67 % (k = 2.5), 99.86 → 99.43 % (k = 4): page 경계의 심박이 둘로 나뉨. 발표하는 검출기의 규칙이므로 논문 / slide의 ECG 숫자를 X17 값으로 바꿨다. 점검 C3의 기준 파일도 `X2_report_paged.md`, `X5_report_paged.md`로

## v3: page buffer (`PAGE_BUFFER`, one flash read per page) — 2026-11-29 (HJJ, branch `tmp`, gate D1 = A, LJH 합의 전: Q26)

- **무엇:** accelerator에 page buffer (1,024 × 32 bit, 1 RAMB36). stream (DMA)에서 받은 word는 늘 buffer에도 쓴다. 새 CTRL 명령 `REPLAY_STATS` (bit 5), `REPLAY_DETECT` (bit 6): 같은 pass를 buffer에서 1 word / clock으로. 공통 상수 `PAGE_BUFFER`, `ACCEL_CTRL_REPLAY_*` 추가. I2 문서 갱신. firmware: page의 첫 pass만 DMA, 나머지는 REPLAY (FIXED는 그대로)
- **왜:** X15b: 3-pass가 2 KB register SPI NAND에서 array를 다시 읽어 running mean + warm-up보다 비쌌다 (37.6 vs 33.9 µJ). X3 (11/26)가 이미 1 pass + buffer가 싸다고 보였다. gate D1에서 리뷰어 2명 모두 A안 (`tmp/me/paper/1129-gate-D1*.md`). **결과 (X15)를 본 뒤의 설계 변경이다** — 논문에 deviation으로 공개
- **검증 (board 없음):** `run_tb_isp_accel.sh` 56 / 56 (ROBUST pass 2, ADAPTIVE / ROBUST DETECT가 replay), `run_tb_dmac_isp.sh` 22 / 22 (+ 새 검사: page당 DMA 정확히 1번), `hw/sim/verilator/run.sh` ALL SoC-LEVEL TESTS PASSED, `bench_page` 8,601 cycle / page (core active 2,998). misc 검사의 "정의 안 된 CTRL 값" 예를 0x20 → 0x80으로 (0x20이 REPLAY_STATS가 됨)
- **자원 (yosys `synth_xilinx`, Vivado 아님):** +1 RAMB36, LUT +44 (+1.5 %), FF +13, DSP 동일. 같은 도구로 이전 설계 = LUT 2,929 / FF 2,966 / DSP 32 (Vivado 2,432 / 2,939 / 36)
- `PAGE_BUFFER` = 0이면 이전 3-pass 동작 (firmware, tb)

## X15 정정 (post-hoc) — 2026-11-29 (HJJ, branch `tmp`)

- X15 규칙의 PL1 이름 "지금 HW"는 틀렸다. 규칙의 비용 model (logical page 1개 = tR 2번 + 4,096 B 출력)은 page를 **한 번** 읽는 설계 (1 pass + 4 KB buffer)다. 지금 PACT는 page register를 3번 지나가고, register가 4 KB 창보다 작은 SPI-2KB에서는 array를 다시 읽는다
- `host/exp2/x15b.py` → `results/X15b_posthoc.md`: 지금 3-pass 설계의 1-page query는 SPI-2KB에서 37.6 µJ (running mean + warm-up 2: 33.9) → node 절감 radio 없음 −11 %, BLE −3 %. 4 KB register (2-plane ONFI)에서는 +12 % / +4 %
- X15 판정 자체 (규칙에 적힌 model 기준 PL1 g = 17 %)는 바꾸지 않는다. 다만 규칙 이름대로 "지금 HW"를 읽으면 ESL 중단 기준 (g < 5 %)에 걸린다 → 사용자 결정 필요. slide S04 / S08, 논문은 "page를 한 번 읽는 설계"로 표기를 고쳤다

## v3: page 단위 event (`PAGE_SCOPED_EVENTS`) — 2026-11-29 (HJJ, branch `tmp`, LJH 합의 전: Q25)

- **무엇:** 공통 상수 `PAGE_SCOPED_EVENTS` = 1 추가 (`host/isp/defs.py` → `isp_defs.vh`, `isp_defs.h` 재생성). page 끝에 열린 event를 매 page flush한다. `02-algorithm.md` page 경계 규칙과 5절 pseudo-code 변경
- **바뀐 곳:** golden (`detect_slow`, `detect_fast`), firmware (`isp_sw.c`, `isp_hw.c`: 매 page `CTRL = FLUSH`), testbench (`tb_isp_accel.v`, `tb_dmac_isp.v`). **RTL (`isp_accel.v`)은 바뀌지 않았다** (기존 FLUSH 명령을 page마다 쓴다)
- **왜:** ESL 주장 "page 하나만 읽어도 전체 log와 같은 답"을 HW에서 성립시킨다. v2.1 규칙에서는 page 경계에 걸친 event 때문에 98.8 % (X6), v3에서 100 % (X6b)
- **검증 (board 없음):** host test 62 PASS (새 test: page j = 한 page 요청), golden slow = fast (두 규칙 모두), `run_tb_isp_accel.sh` 56 / 56, `run_tb_dmac_isp.sh` 22 / 22, `hw/sim/verilator/run.sh` ALL SoC-LEVEL TESTS PASSED. 음성 대조: v2.1 기대값으로는 tb FAIL (586 errors)
- **영향:** page당 event 최대 FIFO_DEPTH + 1. 기존 board 결과 (E3, S1, 600회 이상 bit-exact)는 v2.1 규칙에서 잰 것이다. `PAGE_SCOPED_EVENTS` = 0이면 v2.1과 같다

## X15 추가 — 2026-11-29 (HJJ, 결과 전)

- 지진 방향 기각 (X14 ablation: bandpass STA/LTA가 template보다 좋음) 뒤, 주장을 "page-local 검출은 front-end를 바꾼 뒤에도 아무 page에서 추가 읽기 없이 정확"으로 바꿈. X6b에서 event를 page 단위로 정의 (HW와 같음)하자 PACT 100 % 일치. 추가 읽기 model q + L + M + H로 node energy 이득의 크기를 계산하는 X15 규칙과 ESL 중단 기준 고정. program energy는 W25N01GV datasheet (ICC3, tPP typ)

## X13 구현 수정 — 2026-11-27 (HJJ, CLC smoke test 뒤, 전체 결과 전)

- SCEDC에 CLC의 07-11 01:00 이후 파형이 없다 (모든 채널 / location에서 HTTP 204), pick은 있다. node가 기록하지 못한 구간의 지진은 어떤 방식도 찾을 수 없으므로, **정답은 그 관측소 data가 pick −5 s ~ +1 s에 모두 있는 것만** 쓴다 (W, U도 같은 정답 수). 주 관측소 CLC는 48 h 중 약 25 h만 data가 있음을 결과에 적는다. 판정 기준은 그대로

## X13 추가 — 2026-11-27 (HJJ, 결과 전)

- X12 실패 (ECG V는 범용 1단으로도 쉬움) 뒤, 학습 template의 가치가 큰 영역 (작은 event)으로: 통신 제약 지진 node의 archive 재검색. 육상 관측소 대리 data (SCEDC Ridgecrest 48 h). 규칙과 판정 고정

## X12 추가 — 2026-11-27 (HJJ, 결과 전)

- X11 실패 (node 분류기가 병목) 뒤, 사용자 결정으로 2번 방향: node는 범용 1단으로 "정상과 다른 박동"을 과거까지 다시 골라 창을 보내고, 판정은 host. X12 규칙과 판정 고정

## X11 구현 수정 — 2026-11-27 (HJJ, record 1개 smoke test 뒤, 전체 결과 전)

- 규칙의 "검출 위치 − 7 = R 위치"는 배운 template에서 맞지 않았다 (record 200에서 R과 −10 / +5 sample로 어긋나 16 sample 창의 상관이 무너짐, 정답 R 기준 상관은 N 0.996). 정렬 규칙을 **bank (host)와 code (node)에 똑같이** "±50 ms 안 |x − median| 최대 위치"로 바꿨다. 판정 기준과 나머지 규칙은 그대로

## X11 추가 — 2026-11-27 (HJJ, 결과 전)

- 방향 탐색 결과 (`tmp/me/paper/1127-*`): 공통 knob, history 없음 energy, package 배치, 간헐 실행, code 전송 자체는 선행연구가 있거나 이득이 작아 버림. 남은 빈칸: 저장 raw를 새 template로 node가 과거까지 다시 처리 (1-D node). ECG patch 시나리오 (14일 raw 저장, strip 무선, 사후 구간 요청)에서 X11 규칙 고정

## X8 추가 — 2026-11-27 (HJJ, 결과 전)

- 방향 (사용자 결정): G1 "닫힌 고리". host 2단이 probe로 1단 (template, k)을 맞추고 저장된 과거 log를 다시 묻는다. DIVA (ATC 2021)를 인용하고 차이 (1-D 저전력 node, 수십 byte 1단, open loop가 놓친 event 회복, HW 변경 없음)를 숫자로 보인다
- `experiments.md` X8 규칙 고정 (probe, 2단 오류, template 학습, 비교, energy, 판정). spike 주 허용 ±72 (X1b 진단 근거, X8 결과 전)

## X1b 결과 — 2026-11-27 (HJJ, 규칙 c92aa18 그대로)

- 미리 정한 판정: **PACT-1P와 지금 PACT 모두 "못 미침".** SVDB에서 P1m 0.299 vs MAD 0.906, spike에서 0.273 vs CA-CFAR 0.289 (`results/X1b_report.md`)
- 설계 7종에서 고른 공통 knob은 새 신호 종류로 옮겨 가지 않는다 (모든 검출기, recall 0.01–0.91, ρ < 1). C4' (모르는 신호에 knob 하나)는 설계 7종 안의 LOSO에서만 성립했다
- spike 정답은 파형 시작 시각이라 filter peak가 약 29 sample 늦다 → ±36은 빡빡했다. 미리 정한 보조 허용 ±72로도 결론은 같다
- 보조 (X1b에서 knob을 고른 oracle, 검증이 아님): spike에서 STA/LTA 0.906, running 0.85, PACT 0.79, P1m 0.73–0.83. ECG (128 Hz)는 모두 0.98 (박동이 촘촘해 창이 record 대부분을 덮음)
- X1b 원 data는 git에 넣지 않고 `host/realdata/fetch_x1b.sh`로 받는다

## v2.1 결과 뒤 기록 — 2026-11-26 (HJJ, 결과를 본 뒤 바꾼 것)

결과를 본 뒤 바꾼 것이라 따로 적는다.
- **step FA 운영점 실패:** NONSTAT-R에서 recall ≥ 0.95, bytes 최소 규칙은 k를 1.75로 밀어 bytes 약 60 %가 되어 비교 의미가 없다 (×2 구간에서 pulse가 2.5σ). 논문에는 쓰지 않는다. 대안 (고정 k 비교)은 결과를 보고 고르는 것이 되므로 보조로만
- **X6 filter history:** one-page query가 16-tap filter를 0에서 시작해 DC offset이 있는 ECG에서 page 첫머리 거짓 event가 생겼다 (모든 검출기 공통, NSTDB-ECG 일관성 1.6 %). 15 sample filter history를 읽는 경우를 추가해 두 경우를 모두 보고. HW의 one-page query도 같은 문제가 있다 (Q23)
- **PT 재현:** filter 시작 transient가 학습 구간 threshold를 키워 record 111, 222, 232에서 수 분간 검출이 멈추는 버그를 수정 (첫 0.5 s 제외). 수정 전 Se 97.12 %, 후 99.37 %
- **X5 A2':** host는 받은 sample의 median을 빼고 0으로 채운다 (raw의 DC offset이 창 경계에서 filter transient를 만들지 않게). 규칙의 "나머지는 0"은 유지
- **C4, C5, C6 상태:** `00` 0.2절에 결과 기록. C4는 지지되지 않아 C4' (공통 knob 일반성)로 낮춤

## v2.1 구현 세부 — 2026-11-26 (HJJ, X2 결과를 보기 전)

- code: `host/exp2/` (trials, dets, core, run_x2). 구현하며 정한 세부를 `experiments.md` 1.3절에 적음: D2 초기화 (첫 128 sample), D3 위치 창 (trigger 시작 − STA부터), D5 σ = reference 표준편차 (mean\|y − b\|는 sample마다 계산량이 커서), D5 / D6 16 sample마다 갱신, PACT float 후보 1 = block 평균의 median (golden과 같게, bench10 V9는 sample median이었음)
- PACT float 검증 (부분 13 trial): golden과 종별 F1 차이 ≤ 0.003
- 음향 group은 src_file 16개 (20 clip 중 같은 원 녹음이 있음)

## v2.1 — 2026-11-26 (HJJ, 방향은 LJH 동의 11/24 카톡, 세부 Q22)

결과를 보기 전에 review 2건 (`tmp/me/paper/review-methodology.md`, `review-systems.md`)을 반영했다.
- `00`: 기여를 "page 하나로 끝나 warm-up이 필요 없는 adaptive 1단 + read-path HW"로 좁힘. 700배는 고정 threshold의 예로만. C2–C6 문장, A6를 "raw 보관이 system 요구"라는 전제로, 말할 때 조건 추가
- `experiments.md`:
  - data: MIT-BIH에서 118, 119 제외 (NSTDB와 같은 박동), NSTDB-ECG SNR ≤ 0 dB는 운영점에서 빼고 SNR 곡선만, "7종 신호" 대신 "배경 5 + ECG 2", ECG 계열은 합 0 filter, NONSTAT-R (step 위치 무작위)을 주 지표로, X1b (설계에 안 쓴 실제 event data) 필수
  - split: 짝/홀 → group 단위 LOGO, 공통 knob은 leave-one-signal-out, 집계 trial → group → 종
  - 운영점: 7종 평균 recall 제약 → 종별 제약 (종별 knob 주 표 + 공통 knob 표), infeasible은 "R 미달", byte 예산 운영점 (ρ ≤ 2, 1.5) 추가, grid k 1.0부터, ratio 1.1부터
  - 검출기: 모두 읽을 때 같은 query 조건 (warm-up w), 한쪽 비교, 위치 = argmax(y − b), event 합치기, baseline 구조 grid를 LOGO로 고름, STA/LTA detrigger와 lagged LTA, MAD centered, CFAR 비교식 명시, D0는 "고정 τ의 상한"으로만, ablation A1 (page MAD), A2 (sliding PACT)
  - 통계: group cluster bootstrap CI, paired Wilcoxon + Holm
  - energy: E_buf, e_o 두 값 (외부 / 내부 bus), idle 항, 칩 값은 X0a로
  - X3: {aligned, misaligned} × {3 pass, buffer} 4칸, warm-up 비교, query 길이 축
  - X4: PACT firmware 행 추가
  - X5: PT 재현 먼저, 방식 B / B' / C (압축) / A1' / A2', Se vs bytes 곡선, f / q별 누적 energy
  - X6: warm-up w = 0, 1, 2별 일관성과 비용

## v2 보완 — 2026-11-24 (HJJ, LJH 합의 대기: Q21)

- `00` A7과 0.0절: node가 보내는 것은 event 목록 + event마다 주변 raw 창 W2 (2단이 파형을 봐야 판정), 2단은 host에서 돌아 node energy 예산 밖 (low power가 필요한 것은 1단뿐)
- `experiments.md` 1.3절 bytes: 8 · M → 8 · M + raw 창 (W2 = 128 sample, 겹치면 합집합). event 목록만은 보조 열. X5 주의의 ECG byte 예상 30 % → 46 %로 계산 수정
- 결과를 보기 전의 지표 변경이므로 규칙 고정 원칙에 맞음

## v2 연구 층 제안 — 2026-11-24 (HJJ, LJH 합의 대기: Q20)

- 11/24 교수님 피드백 (Q17–Q19)에 맞춰 연구 층을 다시 씀. v1 연구 층 4개 파일 (`00`, `experiments.md`, `milestones.md`, `README.md`)은 `archive/v1-1110/`로 옮김 (git mv)
- `00`: 문제를 "범용 1단이 쓸 때 고정된다"로, 주장 C1–C9, 가정에 A7 (2단 구조), A10 (recall이 1단의 주 지표) 추가, A3을 창 크기 변수로, A4는 정확도 주장에서 뺌
- `experiments.md`: v2 실험 X0a–X7 (NAND datasheet, 2단 문헌, data 7종과 split, 1단 비교, 창 크기 / align, 같은 platform energy, ECG 2단, 일관성, HW 분리). 검출기 D0–D6 parameter, knob grid, 운영점 규칙 (bytes@R95, split A로 고르고 B로 보고), energy model 식을 결과 전에 고정
- `milestones.md`: 수업 MS1–MS7 (날짜 그대로, MS4는 Q15대로 energy) + 논문 PM1–PM7
- 구현 층 (`01`, `02`, `03`, `interfaces/`, `parts/`)은 바꾸지 않음

## v1 draft — 2026-11-10

- 최초 작성: claim/assumptions, conventions, algorithm (same-page 2-pass adaptive threshold), architecture, I1–I8, P1–P6, experiments E1–E10, milestones MS1–MS6
- 이전 내부 메모와 달라진 결정:
  - coefficient: energy 정규화 → **L1 정규화** (Σ\|h\| ≤ 32767, int32 overflow 불가)
  - 비교: \|y\| > τ → **y > τ** (예측식과 같은 한쪽 방향)
  - σ̂: 이전 page의 지수 평균 → **같은 page (pass 1)** (시차 문제 해결, `00` 0.3절)
  - DMEM 제거, flash를 DMAC memory port에 연결. DMAC AWIDTH 8 → 16
  - accuracy 지표: P_D → **F1** (Pareto front가 의미를 갖도록)
- 독립 검토 반영 (같은 날, 17건):
  - 새 AHB slave 공통 규칙 (`01` 5절): 읽기만 HTRANS로 거름, 쓰기는 HTRANS 안 봄, `sw` 직후 `lw`는 쓴 값
  - Accel FIFO: pass당 닫힌 event 수로 drop 판정, ARM_DETECT / FLUSH는 EVCNT = 0일 때만, POP은 BUSY 중 무시
  - tR 길이: 첫 요청 clock 포함 정확히 TR_CYCLES (I4, I6)
  - 열린 page 닫기: DMAC `FLASH_CTRL` (I3 0x10) + flash `close_pages`, 모든 DETECT 시작 때
  - I1 END에 `t_tx` 추가 (20 byte), 시간 model은 `t_proc = t_dev − t_tx` 사용 (UART 시간 이중 계산 제거)
  - P_FA 이름 분리: 측정 `P_FA,ev`, 예측 `P_exc = Q(k_eff)`
  - FIXED τ: `meta.json`의 `tau_fixed` 하나만 사용 (`02` 8.1)
  - P4 변경 목록 보강 (HREADYOUTM2/M9 배선, PSEL에 따른 EN, sorter 주소), P4 ↔ P5 순환 의존 제거
  - OWNERS의 `hw/` 겹침 제거, HOST mode 검사 범위 명시
- 합의: 팀 검토 전

## 2026-11-10 담당 확정

- P1, P2, P3, P6: HJJ. P4, P5: LJH (LJH 선택, proposal 역할과 맞춤)
- 예외: T6.0 (`host/baseline/`)은 LJH. T5.0 firmware와 출력 형식을 맞추며 board에서 같이 반복한다
- 실험: E2, E5, E6, E8 HJJ / E1, E4, E7, E9, E10 LJH / E3 둘 다 (sim HJJ, board LJH)
- `OWNERS.md`, 각 part 문서 Owner 갱신

## 2026-11-11 P1 구현 (T1.1–T1.7)

- `02` 7.1 예측식: P_exc에 오염 g 반영 (k → k(1+g)), c_cl을 k별 값 c_cl(k)로. E8 측정 결과로 P_D와 N_FA 예측이 seed 10개 평균과 10% 안에서 맞음 (k = 2.0–4.0)
- `golden.py --all`이 표준 설정 외에 drop 검증용 `expected_FIXED_T0_0_1`, `expected_FIXED_T0_0_4`도 만든다 (page당 event > 64)
- `gen.py` 위치 뽑기 규칙 확정: 난수 순서 = 위치 → noise. NONSTAT은 구간마다 t ∈ [구간 시작 + 64, 구간 끝 − 80]

## 2026-11-12 Q1, Q2, Q6–Q8 결정 (HJJ + LJH)

- Q6: P03 core에 wait-state 지원 추가 (`core_ce = HREADY`, P4 파일 안). interface 변경 없음. `01` 5절 갱신
- Q7: jump 직후 곱셈형 word bug → 모든 firmware를 `fix_mul_shadow.py` + `check_image.py`로 build. `01` 5절에 규칙 추가
- Q8: MS1 baseline 8 page = 32 KB. `P5` T5.0, `P6` T6.0 수정
- Q2: T6.0 = `isp.run exp E1` (P6 code). `P6` T6.0 수정
- Q1: 확인만 (spec 변경 없음)

## 2026-11-13 Q9 결정, Q2 보완 (HJJ + LJH)

- Q9: P03 UART receiver가 붙어 오는 byte를 잘못 받음 → final SoC의 `uart_receiver.v` 수정 (P4). I1은 8N1 그대로. P03 board는 PC 쪽 stop bit 2개: `isp.run --stopbits 2` (P6) 또는 `host/baseline/run2stop.py`
- Q2: T6.0 명령에 `--stopbits 2` 추가. `P6` T6.0과 CLI 절 수정
- `isp.plots --no-tr`: P03 board data는 tR 없이 fit (PR #4)


## 2026-11-13 Q10 V9 → ROBUST mode (Q13. LJH 구현, HJJ review 대기)

- `02` 3.5 새 절 ROBUST: page마다 위치 후보 5개 (0, page 중앙값, 512 / 256 / 128 block의 guard 이웃 중앙값), 잔차 합 S_c가 가장 작은 후보 c*, τ = `tau_from_sum(S_c*, K)`, event는 d = y − L_c*로. 3.1 (mode 표), 3.3 (ROBUST는 K·m < 2^32, uint32 그대로), 4.1, 5 (pseudo-code), 7.2 (passes 3, mode별 c_fw / c_sw)
- I1: DETECT `mode` 2 = ROBUST (K ≥ 1). I2: `BSUM[16]` 0x80, `LSUM[5]` 0xC0, `LOC_IDX` 0xD4, `LOC_DATA` 0xD8, `LOC_SEL` 0xDC (256-byte 창 안, 새 명령 없음). RESET이 `LOC_SEL = 0`이라 FIXED / ADAPTIVE는 그대로. I8: ROBUST 표준 설정, `_pages.csv`에 `cand,s0..s4`, `_blocks.csv`, drop 확인용 ROBUST K = 1
- `01` 4.1a와 `defs.py`: `MODE_ROBUST`, `V9_BLK_LOG2`, `V9_NBLK`, `V9_NCAND`, `V9_NTAB`, `ACCEL_BSUM0`, `ACCEL_LSUM0`, `ACCEL_LOC_IDX`, `ACCEL_LOC_DATA`, `ACCEL_LOC_SEL`. `03` 4–5절에 ROBUST 순서
- task: T1.8, T3.6, T5.6, T6.6. P3 / P4 / P5 / P6 Done when에 ROBUST. `experiments.md`: E3 (ROBUST 표준 설정), E4 (ROBUST k = 4), E5 (`--mode ROBUST`), E9, E10, S1 (실제 data, 이번 project에서 함)
- 이유: 실제 data (Q10)에서 지금 ADAPTIVE는 기저선 / DC offset과 page 안 변화에 깨진다 (ECG MIT-BIH F1 0.21 → V9 0.87). 지금 ADAPTIVE, 표준 계수, 기존 vector와 MS1–MS6 결과는 그대로
- 합의: 방향 HJJ + LJH (Q10). 정의 세부와 구현은 HJJ review 대기 (Q13)


## 2026-11-14 실제 data를 기준으로 (HJJ + LJH 합의)

- `00` 0.0 새 절: 대상은 실제 센서 log, 모든 milestone의 주 증거는 실제 data 10종 (S1), 합성 data는 통제 실험 (bit-exact, Gaussian에서 예측식). 0.1 abstract ("read twice" → ADAPTIVE 2 / ROBUST 3 passes, 실제 data 결과), 적용 범위 (Q10의 주장 조건: k 하나로 상한과 0.10 F1 이내, FP 예측은 1회 보정, 범위 밖 사례). 0.2 A9 (기저선) + 실제 data에서 가정 상태 표. 0.3에 (6) Real data, 0.4에 MS7
- `milestones.md`: MS1–MS6의 주 증거를 실제 data로 바꾸고 합성 data는 "통제 실험" 열로. MS7 (실제 data에서 하나의 규칙과 k 하나) 추가
- `experiments.md`: S1을 주 실험으로, MS1–MS7에 필요한 출력 (k 하나 요약, k sweep F1 vs α, board 시간과 model 예측, FP 1회 보정, α 범위의 link 곡선, bit-exact). E1–E10은 통제 실험. `README.md` MS1–MS7
- 이유: SPEC이 합성 data 기준이라 주장이 toy 문제에 머물렀다. 실제 data에서 k를 data마다 정답으로 고른 "0.05 이내"는 튜닝이 들어간 값이라, 주장은 k 하나 고정 (0.10 이내)으로 한다
- 합의: HJJ + LJH (2026-11-14). QUESTIONS 항목 없이 바로 반영

## 2026-12-02 X109 (finite-window baseline)

- X109 run (rules 9658639): Q1 gate passed (17,556 rows, FW2 = FWs), Q2 FW2 / SE33 1.674 (0.93-3.01, worst 4.42; NSTDB-ECG does not reach recall 0.95) -> outside 0.90-1.10; Q3 G2 / FW2 0.590 (0.32-1.09) -> inconclusive, G2 never above FW2 on any signal. `results/X109_finite_window.md`

## 2026-12-02 X111 (실행 전 변경)

- STA/LTA 계열은 규칙의 'recursive STA/LTA'에 맞춰 X93의 재귀 정의 (`x93.stalta_start`, 구조 (T_b, T_a, T_s) ∈ {32, 128} × {8, 32} × {512, 2,048, 8,192}, threshold 2, 3, 4, 5)를 쓴다. 규칙에 적은 'X43 구조 (sta, lta)'는 X43의 boxcar STA/LTA라서 재귀가 아니므로 쓰지 않는다 (결과를 보기 전에 바꿈). E2의 STA/LTA는 T_s = 8,192 구조 4개, k = 3. SS의 '0'은 구성상이며, 구현 확인은 기존 RTL 결과 (X84 · X74의 '혼자 요청한 page = 요청 안의 page')로 갈음한다

## 2026-12-02 X111 (첫 실행 뒤 수정)

- E2 구현 오류 고침: coincidence 계산에서 (시각, station) 행을 `np.sort(axis=0)`로 열마다 따로 정렬해 station 번호가 섞였다 → network trigger가 0개로 나옴. 행을 그대로 두고 시각으로만 정렬하도록 고쳤고, trigger 집합 비교는 10 s 창 bucket 대신 '10 s 안에 짝이 없는 trigger'로 센다. 규칙 (정족수 3/6, 10 s, 계획 20개)은 그대로
- E1c 추가 (탐색, E1 결과를 본 뒤 · 계산 전에 고정): page event 집합의 '조금이라도 다름' (E1) 외에, 한쪽 답에만 있는 event (다른 쪽에 ±1 s 안의 event가 없음)의 비율. E1의 큰 불일치가 경계 sample 흔들림인지 event 유무의 차이인지 가르기 위함
- 첫 실행의 E1 결과 (바뀌지 않음): E1a 지지 (running mean L = 2: T_s = 512 최대 0.19 %, T_s = 8,192 최소 76.68 %, ρ = 0.95), **E1b 지지 안 됨** (L = L*에서도 최대 40.61 %)
- X111 재실행 (E2 고침 + E1c): E1a 지지, E1b 지지 안 됨 (L = L*에서도 page 불일치 최대 40.6 %), E1c (탐색): 한쪽에만 있는 event가 L = L*에서 running mean 5.6 % 이하, STA/LTA 최대 13.3 % (예측 '< 10 %'는 running mean만 맞음), **E2 지지: L = 2, T_s = 8,192에서 3/6 network trigger의 4.6–6.2 % (평균 5.2 %)가 질의 계획에 따라 바뀜** (schedule은 구성상 0). `results/X111_cut_dependence.md`

## 2026-12-02 SM13 · SM13b · SM13c (AVO Iliamna smoke)

- SM13: 실행 불가 (D2p 0.077) — station에서 약한 VT, int16 이득이 순간 신호에 맞춰짐. SM13b (이득 보정, 정답 = station SNR ≥ 5): 실행 불가 (0.069) — 검출이 P보다 0.5–4.5 s 늦고 ±1 s 창이 놓침 (Ridgecrest 관행을 규칙에서 빠뜨림). SM13c (창 [P − 1 s, P + 5 s], 사후 변경, smoke만): 실행 가능, G_{L*} / D2p 0.933 (S1 만족), page-local 0.979 (손실 없음) → NO-GO. `results/smoke/SM13*_avo.md`, ARGUMENT 32 · 33

## 2026-12-03 00:35 — SM15 결과 (X112 실행 가능성, HARP 지진)

- 규칙 그대로 실행 (commit 2945fbb). ComCat 후보 121개 중 청음기 SNR ≥ 5 정답 25개 (file별 0, 3, 6, 2, 4, 10). 판정: **GO (실행 가능)**
- 명제 P (보고만): (a) R2w / D2p 1.033 (file별 0.38–1.66으로 흩어짐), (b) R2w − D2p +0.009 → 맞음. G_L* 0.997, G2 0.914
- 주의: (b) 10× 정답 byte에서 recall이 모든 검출기에서 약 0.02로 낮고, recall 0.95는 낮은 threshold (byte 1–5 MB / file)에서만 닿는다. 정답 25개는 작은 표본이다. X112 확인 실험은 같은 deployment의 새 file로, 이 주의를 규칙에 넣어 세운다

## 2026-12-03 01:35 — X112 결과 (규칙 그대로, commit 162908b · e7bfbe9)

- download 4.37 GB (flac 8개, 변환 뒤 삭제). 지진 정답 39개 (file별 3, 1, 2, 0, 5, 1, 11, 16), 정답 ≥ 3인 file 4개
- **E 지지:** R2w / D2p (a) 기하평균 0.984, G_L* 1.000. 그러나 recall 0.95에 필요한 byte가 raw의 4.7–47 %이고 10× 예산 recall은 모든 검출기 0.006 → 지진 쪽 비교는 false alarm이 지배하는 운영점에서의 비교이며 판별력이 낮다 (ARGUMENT 35)
- **W1 · W2 판정 안 함 (실행 불가):** 포함 unit 1개 (DCPP-A_01n; 나머지는 '예산 안 설정 없음' 2개, '절반당 call < 10' 1개). 그 unit 값 (보고만): R2w − D2p −0.127, G2 − D2p −0.030
- 종합: 지지 아님 (W 판정 안 함)

## 2026-12-03 02:15 — X112b 결과 (탐색)

- file 단위 held-out, label ≥ 10인 file 6개. D2p ≥ 0.3인 file이 1개뿐이라 W1 · W2 **판정 안 함**
- 설명 (판정 아님): page-local은 6개 file 모두에서 D2p보다 낮다 (−0.006 … −0.135). warm-up (G2)은 6개 모두 D2p − 0.001 이상이다. 다만 5개 file은 D2p recall이 0.02–0.22로 낮아 차이의 크기가 작다 (예산 안 검출 가능성이 먼저라는 ARGUMENT 35 원리와 같음)

## 2026-12-03 03:40 — X111b 결과 (규칙 그대로)

- 정답: 6 station 중 3개 이상에 pick이 있는 catalog event 2,009개
- **E2* 지지:** L*에서 연속 warm-up은 질의 계획에 따라 3-of-6 trigger의 0.62–1.66 % (평균 0.91 %)를 바꾼다 (L = 2에서는 5.21 %). schedule은 구성상 0
- **E3 지지 안 됨 (trigger 수 기준):** schedule (W = L*) 대 deep (W = L* + 32): network recall은 7 구조 모두 schedule이 같거나 높다 (+0.003 … +0.010, 평균 |차| 0.0061 ≤ 0.01). 그러나 trigger 수가 1.23–2.50 % 많아 (6 구조가 2 % 초과) 기준 (≤ 2 %)을 넘는다
- 실행 메모: X111b가 끝날 무렵 par4 GL 전력 (OpenROAD)과 par4cg가 함께 돌아 잠시 worker 3개였다

## 2026-12-03 04:40 — X113 결과 (규칙 그대로)

- Q1 지지: 고래 사용자는 지진용 θ_s에서 10× 예산 recall 0.060, 고래용 θ_w에서 0.141. θ_s는 어느 file에서도 recall 0.95에 닿지 못함
- Q2 지지 안 됨: 지진 사용자는 θ_w에서도 4 file 모두 recall 0.95에 닿고 byte는 θ_s의 1.20배 (기하평균; 예측 ≥ 2배)
- 종합: 지지 안 됨
- 실행 메모: 대기 script의 pgrep이 자기 명령줄에 걸려 X113 시작이 약 30분 늦었다 (결과에는 영향 없음)

## 2026-12-03 09:57 — X103 결과 (규칙 그대로, 08:40 변경 포함)

- par4cg (PLACE_DENSITY 0.35)는 1시간 13분에 배선 DRC 0으로 끝남. GL = RTL (25,876 clock)
- G1 · G2 · G4 지지 (std cell 면적 1.029배, macro 전력 0.48배), **G3 · G5 지지 안 됨**: 전체 전력 66.0 대 78.3 mW (0.843배), page당 에너지 9.0–10.4 µJ (M4 bound 하한 9.5 µJ와 겹침)
- clock network이 20.6 → 27.9 mW로 늘어 flop · macro 절감 (−20.6 mW)의 상당 부분을 깎음 (CTS가 gate 161 → 3,690 복제, 배선 1.20배)

## 2026-12-03 09:58 — X105 보류 (실행 안 함, 결과 없음)

- 이유: X103 결과 (ARGUMENT 39)로 논문은 datapath의 에너지 이득을 주장하지 않는다. X105는 P&R 2회 + full-SoC gate 수준 흐름 신설이 필요한데 주장에 쓰이지 않는다. 원고는 범용 core 비교가 static bound임을 명시
- 규칙은 그대로 둔다 (나중에 에너지 주장이 다시 필요하면 그대로 실행)

## 2026-12-03 10:08 — X114 결과 (규칙 그대로; P2 처리만 코드 수정)

- P1 지지: recall 0.95 운영점의 list는 모든 C1 data에서 dial-up 몫 (4 MB/일) 안. 하루 list는 Iliamna 0.5–9.5 KB, HARP 지진 12–135 KB, HARP 고래 210–870 KB
- P2 판정 불가: 측정한 k 범위 (≤ 6)에서 하루 후보가 SBD 몫 (9개)까지 내려가지 않음 (가장 적은 값 Iliamna 45–1,179, HARP 지진 1,243–7,168, 고래 208–10,953). 처음 코드가 이 경우를 recall 0으로 채웠고, 결과를 보고 '판정 불가'로 고침 (규칙이 이 경우를 정하지 않았음; 외삽 안 함)

## 2026-12-03 10:17 — X115 결과 (규칙 그대로) 와 해석

- 계산 결과: B1 지지 (0.444), B2 지지 안 됨 (R2w −0.444). 그러나 held-out은 ILW 하나에서만 가능했고 (ILW는 k = 30에서도 하루 36개 이상이라 다른 두 station의 선택 집합이 비고, ILW 자신의 운영점은 하루 45–99개), 그 운영점은 SBD 몫 밖이다 → **SBD 운영점에 대해 정보 없음**으로 읽는다 (규칙에 실행 가능 조건이 없었음을 기록)
- in-sample (station 자신에서 하루 ≤ 9개인 최선점): ILNE stream 0.21, page-local 0.24, warm-up 0.21; ILS 0.33 (3개 중 1개)

## 2026-12-03 11:05 — SM16 첫 실행: reader 버그로 station 2개만 읽음 → reader 고쳐 다시 실행

- 첫 실행 (`results/smoke/SM16_obs_eq_run1_reader_bug.md`): G10D (int32 인코딩 3)와 G02D (rate 표기 factor > 0, multiplier < 0)를 `seis.records`가 읽지 못해 fill 0 → 판정 NO-GO (station 2개). 읽은 두 station (FS09D, FS13D)은 정답 62개, recall 0.95에 raw의 0.13 %
- 고침: `sm16.py` 안에서만 reader를 고침 (공용 `seis.py`는 예전 결과 재현을 위해 그대로). 규칙 · station 선택 · 창은 바꾸지 않음. 다시 실행한 결과로 판정

## 2026-12-03 11:05 — SM16 결과 (reader 고친 재실행): GO

- station 4개 fill 1.000, 정답 83 (G10D 16, G02D 5, FS13D 30, FS09D 32). D2p가 recall 0.95에 raw의 0.02–0.13 % (중앙값 0.10 %) → 실행 가능 · 예산 안 검출 가능 → **GO**
- 보고만 (명제 P): (a) R2w / D2p 기하평균 0.979, GLs 1.001, FW2 0.970; (b) 10× recall R2w − D2p −0.040 (G10D 0.75 대 0.83)

## 2026-12-03 11:16 — X116 결과: 판정 불가 (실행 가능 조건 미달)

- 2013-04-26 + 7일, G10B · FS20B · FS01B · FS05B: 정답 18 (3 · 1 · 2 · 12) → 정답 ≥ 3인 station 2개 (조건 3개) → 모든 판정 '판정 불가'
- 방향 (판정 아님): D2p (c) 중앙값 0.029 %, R2w / D2p 1.034, (b) 차 −0.026, GLs / D2p 1.002; recall 0.95의 하루 후보 1–19개
- 원인: 2012–13 배치에서 가장 지진이 많은 7일도 M ≥ 2가 14개 (SM16 주 38개). → X116b (겹치지 않는 다음 21일)

## 2026-12-03 11:36 — X116b 결과 (규칙 그대로): 종합 지지

- 2013-05-03 + 21일, G10B · FS20B · FS01B · FS05B (fill 1.0, 1.3 GB). 정답 45 (15 · 3 · 7 · 20)
- E1 지지 (D2p가 recall 0.95에 raw의 0.002–0.122 %, 중앙값 0.039 %), E2 지지 (R2w / D2p 0.749), E3 지지 ((b) −0.024), E4 지지 (GLs / D2p 0.999), S2 지지 (하루 후보 1–40개, list ≤ 0.32 KB/일; SBD 몫 9개/일은 한 station 빼고 넘음)
- 결과 파일 머리의 'M ≥ 2: 14'는 X116 주의 값을 물려받은 표기 (21일에 대해 센 값 아님)

## 2026-12-03 11:55 — A5 리뷰 반영 (원고 문장 · 표기)

- A5 (`tmp/me/paper/1203-rev-A5-iotj.md`): reject 0.30 / major 0.57 / minor 0.11 / accept 0.02. 지적을 결과 파일과 git으로 확인한 뒤 고침
- SPEC 머리 시각 정정: SM16 10:55→10:52, X116 11:10→11:05, X116b 11:20→11:17 (commit 시각; 규칙 commit이 data 받기 전이라는 순서는 그대로, 머리에 적은 시각만 commit보다 늦게 적혀 있었음)
- 원고: OBS station별 비 (0.82, 1.07, 1.02, 0.35; 기하평균 0.75는 FS05B 하나가 정함), 판정 안 한 X116 주의 방향, 'X116b는 X116 숫자를 본 뒤 정함' · 'E1 1 %는 smoke 값의 10배' 공개, SBD 몫에 맞는 station은 4개 중 1개, X115 등록 판정 (B2 not supported)과 해석, in-sample page-local 숫자 삭제, X75 예측 변수 3개 미지지 공개, Prop. A 방향 표현 ('multiplied by at most'), Iliamna 66–1,262, 초록의 자기모순 구 삭제, 'larger where detectable' 삭제, data availability에 Cascadia 7D와 인용

## 2026-12-03 12:05 — X117 구현 보충 (결과 전): k 범위

- 저장된 SM16 curve는 k ≤ 6이어서 하루 9개 이하인 stream 설정이 없다 (가장 적은 설정도 SM16 평균 29개/일). 규칙의 θ0를 정할 수 없으므로, θ0는 SM16 data에서 stream D2p를 X115와 같은 k 범위 (1–6 0.25 간격 + 6.5–30 0.5 간격)로 다시 계산해 고른다 (선택 규칙은 그대로). 목표 재질의의 k도 같은 범위. 결과는 아직 보지 않음

## 2026-12-03 11:58 — X117 본 계산 중단 (system 메모리 부족으로 Claude Code가 background 작업을 멈춤)

- θ0 단계는 끝남 (c33d6f0). X116b 본 계산은 결과 파일을 만들기 전에 멈춤 → 결과 없음, 규칙 그대로. 다시 실행은 사용자 확인 뒤 (메모리 사용을 줄인 실행: worker 1개, 검출기별로 결과를 모아 바로 해제)

## 2026-12-03 12:05 — X117 재실행 (정진님 지시: 메모리 20 GB, worker 2개)

- `systemd-run --user --scope -p MemoryMax=20G`로 두 worker 합계를 20 GB로 묶음. x117.py는 검출기마다 중간 배열을 해제 (계산 내용 · 규칙은 그대로)
- 12:38: 20 GB cgroup 안에서 worker 2개가 OOM (결과 없음). worker 1개로 다시 실행 (같은 한도). 계산 · 규칙 그대로
- 13:01: worker 1개도 OOM. 측정: GLs (Ts = 8192, L* = 12) 하나가 약 17 GB. 원인: `dets.lookback`이 page별 결과를 view로 모아, 각 view가 (L+1) page 배열 전체를 붙잡음. 고침: 조각을 `.copy()` (값은 bit 단위로 같음; 무작위 입력에서 Ts = 512, 8192 확인). 예전 결과는 영향 없음 (메모리만). worker 2개, 20 GB로 다시 실행

## 2026-12-03 13:21 — X117 결과: 종합 불지지 (T1b 지지, T1a · T2 불지지)

- 실행 가능 (질의 정답 45, station 4). θ0 daily list (SM16에서 9개/일로 고정) recall 평균 0.362, X116b에서 하루 0.4–1.7개
- T1a 불지지 (목표 R2w 0.688 < 0.90), **T1b 지지 (+0.326)**, T2 불지지 (R2w − D2p −0.267; FS20B 0/3 하나가 크게 끌어내림). 보고: 목표 GLs = D2p = 0.954, 질의 entry 하루 1.2–2.6개, 질의당 읽기 R2w 4 page, GLs 4 + L* page
- 해석 (결과 뒤, `results/X117_targeted_requery.md` Reading): page-local miss 7건 중 6건은 창 안 첫 trigger가 사건 앞 잡음 (35–48 s 전 4건, 약 4 s 전 2건). page 시작 과도 현상 아님

## 2026-12-03 13:30 — X117b 결과 (SM16 data): 종합 불지지 (U1 · U2 · U3 모두 불지지)

- 질의 정답 83 (station 4). station 평균: 목표 R2w 0.865, GLs 0.839, D2p 0.889; 사건 가중 R2w 0.831, GLs 0.855, D2p 0.867
- U1 불지지 (GLs − D2p −0.050; G02D 5개 중 1개 차이가 −0.20), U2 불지지 (R2w − D2p −0.024 > −0.03), U3 불지지 (GLs 사건 가중 0.855 < 0.90)
- 보고: θ0 daily list (이 station에서 고른 in-sample) 0.344; page-local miss 14건 모두 '답했지만 사건 앞 trigger'
- ARGUMENT 44의 원리 ('pick 답이면 warm-up')는 확인되지 않음 → 45절

## 2026-12-03 14:00 — A6 리뷰 반영

- A6 (`tmp/me/paper/1203-rev-A6-iotj.md`): reject 0.27 / major 0.60 / minor 0.11 / accept 0.02. 가장 큰 지적: X117 이득은 질의 때 θ가 아니라 기록에서 옴 (write-time 낮은 threshold log로 41/45 — 결과 파일로 확인, 탐색)
- 원고: 절 이름 'Looking up the stored record …', 단위 통일 (θ0 13/45, 25/83; 사건 수로), θ0가 놓친 32개 중 26–29 회수, 답의 정밀도 (134개 중 38 visible, 33 약한 catalog 사건 창, 63 그 밖), 종합 불지지를 초록 · 표 · 기여에 명시, write-time log 기준선 문단, novelty 재진술 (S5 + 고정 시작 schedule + link 몫 평가; 재실행 자체는 VoxNet), 결론 문장, 숫자 수정 (θ0 0.4–1.7/일, ≤ 6.3 entries/일, '평균' 9개/일, raw 창 12 KB · 170배, OBS recall 차 평균 0.03 · 한 station 0.12)
- 결과 파일: `X117_targeted_requery.md` Reading의 '16/45' → 13/45. SPEC X117b 머리 시각 13:35 → 13:24 commit 8d6de89

## 2026-12-03 14:21 — X118 결과: 종합 불지지 (V1 · V2 불지지)

- 실행 가능 (file 6개). held-out J: θs −0.020, θw D2p 0.046 (R2w 0.045, GLs 0.044). V1 +0.066 < 0.20, V2 0.046 < 0.30
- θs는 예측대로 존재를 가리지 못함 (J ≤ 0). θw도 15분 존재를 거의 가리지 못함: 한 단계 에너지 trigger의 판별력 부족 (X113 θw 10× recall 0.14, X115와 같은 원인)

## 2026-12-03 14:37 — 정정: X116b의 page-local 비 0.351은 G10B (FS05B가 아님)

- `x116.py`는 station별 값을 이름순 (FS01B, FS05B, FS20B, G10B)으로 출력하는데, 결과 파일 머리는 다른 순서로 station을 적었다. A5 리뷰가 이를 FS05B로 읽었고, 확인 없이 원고 (11:55)에 따랐다. curve에서 직접 다시 계산해 확인: G10B 220,728 → 77,389 byte (0.351). 원고 · 결과 파일 주석 고침, `x116.py`는 표 머리에 순서를 적도록 고침 (X120 결과 파일에도 주석 달 예정)
- 그림: Fig. 3 (OBS station별 recall 0.95 byte), Fig. 4 (저장 기록 조회) 추가 (`host/exp2/fig_iotj.py`, Origin 형식)

## 2026-12-03 14:51 — X120 결과 (AACSE): 종합 불지지 (E2 불지지; E1 · E3 · E4 지지)

- station LA33 · LA34 · LA32 · LT13 (LD35는 fill 0으로 건너뜀), 정답 30 (9 · 11 · 4 · 6). E1 지지 (D2p raw 0.067 % 중앙값), **E2 불지지 (R2w / D2p 2.76; LA32 15.5배, LT13은 page-local이 0.95에 못 닿음)**, E3 지지 (−0.032), E4 지지 (GLs / D2p 0.80)
- 결과 파일의 station 열은 이름순 (주석 추가). 해석과 새 예측 → ARGUMENT 50, X119b

## 2026-12-03 14:55 — X119 · X119b 결과: 둘 다 종합 불지지

- X119: unit 18, Spearman 0.318 (p 0.198) → R1 불지지; 3분위 손실 +0.026 / +0.041 → R2 불지지
- X119b: Q1 불지지 (AACSE 중앙값 0.646 < Cascadia 0.661), Q2 지지 (LA32 0.796, LT13 0.655 > LA33 0.638)
- 측정 문제 (결과 뒤 발견): 정의한 ρ_E는 정답 창 안 sample의 편차 몫이라, 창이 page를 많이 덮으면 (지진 창 약 31 s / page 41 s) 배경 편차까지 event 몫으로 센다 — 지진이 거의 안 보이는 HARP file도 0.40–0.60. → ARGUMENT 51, X119c

## 2026-12-03 15:00 — X119c 결과: 종합 불지지 (같은 unit 재시험)

- 초과 편차 ρ_E: Spearman 0.023 (p 0.93), 3분위 손실 +0.041 / +0.023 → R1 · R2 불지지. X119b Q1 · Q2도 불지지 (AACSE 중앙값 0.212 < Cascadia 0.383)
- 고래 call은 ρ_E 0.004–0.05인데 손실 최대 0.135, OBS 지진은 ρ_E 0.29–0.61인데 손실 ≤ 0.12 → 손실 크기는 시작 scale 배율만으로 정해지지 않음 (ARGUMENT 52). 같은 unit의 추가 재시험은 하지 않음

## 2026-12-03 15:06 — A7 가상 리뷰 (reject 0.28, major 0.62) 지적 반영 (file과 대조해 확인한 것만)

- E1 · E9: 알래스카 page-local 2.76은 0.95에 닿은 3 station의 기하평균, warm-up 0.80은 LT13 한 station (0.42)에서 옴 → station별로 적음
- E2 한계 절 '배치 하나' → 둘. E3 OBS 목록 1–413/일, ≤ 3.3 KB/일 (X120). E4 · E6 page-local '쓸 수 있다' · 'Prop. P 지지' 문장을 Cascadia로 한정. E5 증거 표 머리 고침. E7 ρ_E 이야기 (call의 ρ_E가 크다, 알래스카 coda가 ρ_E를 올린다)는 X119c와 모순 → 삭제 · 고침, 소절 제목 고침. E8 '18 unit' 범위 고침. E10 · E11 결론 문장 고침. E12 label 중복 제거. E13 Data Availability에 XO. E14 명제 P '정확히'는 배경 scale 기준임을 명시, baseline 차이 언급
- E15 (비용 절의 1 kHz 표기)는 확인하지 못해 반영하지 않음

## 2026-12-03 15:16 — 명제 (schedule 최적성) 추가 (ARGUMENT 53)

- S5 + raw 재계산 + warm-up ≥ L + 동시 run ≤ m 이면 최악 질의 읽기 ≥ q + L + ⌈L/(m−1)⌉, 명제 C의 schedule이 이 하한에 닿음. 증명을 원고에 넣고, `host/exp2/opt_schedule_check.py` (N = 18 page의 모든 시작 집합 전수 탐색, L 1–5, m 2–4)로 확인: 모두 일치
- 초록 · 기여 · 표 II · 관련 연구 (pane/epoch 정렬과의 차이)에 반영. A7 '기여가 얇다'에 대한 답

## 2026-12-03 15:40 — 기록 시각 정정

- 12/3 오후 SPEC · ARGUMENT · handoff에 적은 시각 몇 개가 실제 (git commit 시각)보다 10–70분 늦게 적혀 있었다 (예: X122 · X123 규칙 '16:40' → 실제 commit 15:30). 모두 commit 시각으로 고침. 규칙 commit은 모두 해당 결과 commit보다 앞선다 (순서는 바뀌지 않음)

## 2026-12-03 15:40 — X122 결과 (end-to-end): 종합 불지지 (G1 · G2 · G5 불지지; G3 · G4 지지)

- G1: S 1일 안 도착 중앙값 0.87 (< 0.90). G2: S ≥ F인 station 5/8 (< 6). G3 · G4 지지. **G5 불지지: 연속 warm-up도 다른 page 0개 (8 station × 37,969 page)**
- 알래스카 세 station에서 S의 θ (같은 배치 다른 station에서 고름)가 k = 3이라 후보 300–485/일 → 창이 몫을 넘어 backlog (날짜 순)이 쌓여 1일 안 0.00–1.00. F는 Cascadia에서 고른 k = 6으로 후보 9–30/일
- 해석과 재시험 → ARGUMENT 54, X122b (Z5 station, 결과 전)

## 2026-12-03 15:52 — X123 결과 (Z5 Gorda): 종합 지지 (F1 · F2 · F3 지지)

- station GB100 · GB210 · GB220 · GB030 (정답 24: 3 · 13 · 7 · 1). F1 D2p raw 0.544 % 중앙값, F2 GLs가 D2p가 닿는 모든 station에서 닿고 비 0.999, F3 −0.000. page-local은 보고만: 1.66배
- 주의 (결과 뒤 관찰, 원고에 밝힘): GB210은 recall 0.95에 raw의 51 %가 들고 (하루 후보 18,052), 10배 byte에서 recall은 0.01–0.11로 낮다 — 이 배치는 '쉬운' data가 아니다. warm-up이 stream과 같다는 것은 이 어려운 운영점에서도 성립

## 2026-12-03 16:05 — X122b 결과 (순위 요청, Z5 새 data): 종합 지지 (H1 · H2 지지)

- Z5 4 station에서 S' 1일 안 도착 중앙값 1.00, S' ≥ F 7일 안 4/4. GB210: S' 1.00 대 F 0.00 (7일 안 0.15; F는 후보 524/일로 날짜 순 backlog가 쌓임), GB220: 1일 안 S' 1.00 대 F 0.57
- 보고 (이미 본 data): X116b + X120에서 S' 1일 안 중앙값 1.00, S' ≥ F 7/8 (G10B만 F가 높음: 0.93 대 0.73)
- 주의: Z5의 정답 수는 1 · 3 · 13 · 7로 작다. 연속 warm-up의 page 차이는 여기서도 0 (12 station 모두)

## 2026-12-03 16:11 — X124 결과 (판정): P1 불지지 → 규칙대로 S5를 중심 주장에서 내림

- OBS 12 station, catalog 조회 542개: 연속 warm-up이 일일 질의와 다른 조회 1개 (0.18 %, FS05B, event 1개), 정답 지진 검출이 갈린 경우 0. 고정 시작은 0 (구현 확인)
- 결정 (X124 규칙에 결과 전 고정): S5는 보장 (부수 성질)으로만 적고, 원고를 'warm-up 기본값 · page-local 불신뢰 · 읽기 하한' 짧은 논문으로 줄인다 → ARGUMENT 55
- 2026-12-03 19:01 [P6] 문제 A 정의 (ARGUMENT 58: 문제 · SLO-W/SLO-E · 시스템 · 정책 F/R1/D/S0/S, 요구마다 근거 · [H]), 논증 (59), X125 규칙 등록 (참고래 8 kB/h 상한, 개발 DCLDE · 확인 NEFSC 6일)
- 2026-12-03 19:12 [P6] X125 결과: G · P1 · P2 · P3 모두 지지 (확인 NEFSC 6일: F 0.824, R1 0.912, D · S0 · S 1.000); 개발 data에서는 순위가, 확인 data에서는 저장 (지연 여유)이 주역. ARGUMENT 60
- 2026-12-03 19:57 [P6] X126 규칙 등록 (Cape Cod Bay 2019 참고래, 5 channel × 15일, X125 고정값 그대로, 검토자 = 공개 CNN label ≥ 0.75), waveform 받기 전
- 2026-12-03 20:51 [P6] ARGUMENT 61: 문제 A 선행연구 (Lance, CarTel/ICEDB, Europa Clipper, RAPID, DMON). 57.3 정정; 순위 · 이월은 선행연구, group 확인 되먹임만 미발견 (효과 작음)
- 2026-12-03 21:39 [P6] X126 결과: 모두 지지 (F 0.790, R1 0.979, D 0.900, S0 · S 1.000; 75 node-day, 놓침 240시간). 되먹임 몫은 N/2에서만 (+0.030). ARGUMENT 62
- 2026-12-03 21:50 [P6] 원고 v7 (ARGUMENT 63): 제목 'Streaming-Accurate Re-Runs ...', S5 → 재현성 성질 R, SLO-W, Related Work (+Lance 상세, CarTel, RAPID, Europa), Gorda (X123), 새 절 sec:eval:retrieval (X122b, X125, X126, fig_retrieval), X124 공개, 한계 · 결론 · data · bib. 12쪽
- 2026-12-03 22:00 [P6] A8 가상 리뷰 (reject 0.45 / major 0.47 / minor 0.08) 반영 1차: 기여를 '재귀 trigger 재실행의 시작점' (E1 (a))으로 세움, abstract 250 단어, 최적성 가정 (≥ L warm-up) 명시, 'matched or beat' → '11/12 station 5 % 이내, 1곳 더 적음', 8 kB/h → 후보 예산으로, ranking은 known 명시, 에너지 문장 모순 제거, 숫자 불일치 (7 % → 0.82–1.07, M 5.4, Gorda 4/4), 내부 label (X75, E1) 제거, Spearman r_s
- 2026-12-03 22:13 [P6] X127 결과: P1 · P2 지지 (J 0.992, 정답 검출 차 0), 하루 재시작 J 0.9998 (stride 하루 고정 시작으로 해석); ARGUMENT 64; 원고 문단 추가
- 2026-12-03 23:36 [P6] X128 결과: P1 · P2 불지지 (B1 0.697 vs 조회 0.717); 원고에서 '3배' 삭제, X128 문단; ARGUMENT 65
- 2026-12-04 04:33 [P6] X129 Blanco W1 · W2: 둘 다 가능성 미달 (정답 16 · 8, station마다 1–2개) → 판정 안 함, 보고만 (GLs / D2p 1.001 · 1.001)
- 2026-12-04 04:33 [P6] X129b (AACSE 새 8 station): W1 종합 지지 (정답 44, F1 0.104 %, F2 GLs / D2p 1.000, F3 +0.000); W2 가능성 미달 (정답 12) → 보고만 (GLs / D2p 0.997). F3 bootstrap · F4 (event 일치도)는 x129 script에 빠져 있어 따로 계산 (X129c)
- 2026-12-04 04:33 [P6] X132 결과: P1 · P2 지지 (확인 16 unit, 정답 56: B1 0.500, 형식 맞춘 조회 0.929, +0.429). 개발 12 station (보고): 둘 다 0.756 (동률). ARGUMENT 66
- 2026-12-04 04:33 [P6] X131 공중음파가 4시간 멈춘 원인: Yasur 파일은 첫 record 뒤 header가 little-endian이라 blockette 사슬을 무한히 따라감. `exp2/seis.py` records()가 record마다 byte 순서를 판정하고 (연도 1950–2100), word order 0인 Steim word를 뒤집고, 사슬 길이를 묶도록 고침. 이어진 record 시각 간격 0, 값 범위 정상. vectorized `steim_fast` (400 record × 4 파일 bit 일치) 적용, class별 row 파일로 두 worker 재시작
- 2026-12-04 04:40 [P6] 원고: Table III (evidence by proposition) 삭제 — 네 번째 배치 · X127 · X128 · X132가 빠진 낡은 요약이고 13쪽째를 혼자 차지; 12쪽
- 2026-12-04 06:05 [P6] X130 결과: P1 · P2 · P3 지지 (수직 channel 무손실 2.9–5.9 MB/day, dial-up 몫 안 8/12; 다성분 10–21 MB/day, 7/7 초과; SBD는 압축 하루의 0.0025 % 이하). 고정 결정대로 'Does the list fit the link?'에 문단, Table I에 두 행: dial-up 단일 channel node는 압축 원본을 보낼 수 있고, 선택은 다성분 · SBD · float에서 필요
- 2026-12-04 06:33 [P6] X131 결과: 공중음파 · 구조물 · 환경음향 P1 · P2 (· P3) 지지 (J 중앙값 0.991 / 0.994 / 0.992, 설정 100 %가 J ≥ 0.95; 음향 검출률 차 0.0003). 육상 지진 P1 · P3 지지 (0.991, 0.000), P2 불지지 (85 %, 최저 0.931; T_b = 32 설정, SBL 하루 약 12,000 사건). page-local J 중앙값 0.43–0.77 (보고). 규칙대로 원인 해석 → X133 등록 (06:32), 같은 6 station 새 기간 다운로드 시작
- 2026-12-04 06:36 [P6] X129c (X129b W1 남은 판정): F3 bootstrap CI [0, 0] 지지; F4 event 일치도 0.9894 (기준 0.99) 불지지, 최저 LT15 0.970, 정답 검출 42/44 같음. 사건 많은 station (LA29 10,668)이 합산을 좌우 — X133의 ε 원리와 같은 방향. 원고 일치도 문단에 그대로
- 2026-12-04 07:44 [P6] X133 결과: M2 · C1 · C2 · C3 지지 (ε = 0.005: X131 land 모든 설정 J ≥ 0.95, 중앙값 0.9998; 새 기간 0.9999, 검출 차 0). M1 불지지 (사건 밀도와 1 − J의 Spearman −0.23): '빽빽한 운영점' 해석은 틀림. 탐색: 어긋남은 T_s와 함께 커짐 (+0.31), T_b 짧을수록, SBL. 새 기간은 ε = 0.05도 통과 (0.997, 100 %) → ε = 0.005는 충분함만 보임. 원고: 새 절 sec:eval:classes (X131 + X133), 명제 A 뒤 ε 문장, 기여 bullet, X129c 문단; 군더더기 줄여 12쪽
- 2026-12-04 07:50 [P6] X134 결과 (같은 data 기전 확인): ε = 0.005에서 X129b W1 event 일치도 0.9995 (최저 0.998), 정답 검출 같음 → P1–P3 지지. 고정 결정대로 원고 문장 교체 ('같은 data에서의 확인'으로 표시)
- 2026-12-04 07:50 [P6] 가상 리뷰 A9 (tmp/me/paper/1204-rev-A9-iotj.md): reject 0.40 / major 0.48 / minor 0.10 / accept 0.02. 글 항목 반영: byte 정의를 code (core.nbytes: 8 B 항목 + 128 sample 원시 창)에 맞춤 (E5), 'deployed trigger' → 미리 조정한 θ0 (E4), scan 비용 숫자 통일 (최대 약 2 %), OBS 후보 수 1–40 (Cascadia) / 최대 413, '정확한 일치는 시작 고정에서만'을 재귀로 한정 (유한 창 예외), 에너지 문장 'measured' 명시; ρ_E · 고래 신규 file · Alaska 문단 압축; 12쪽. 저자 표기는 11월 첫 원고부터 같아 그대로 둠
- 2026-12-04 07:52 [P6] A9 E1 글 보강: 'Where the read bound matters'에 32 kHz 녹음기 계산 (자정 재시작 조회 1건 = 하루 예산의 9–28 %, 매시 재시작 0.4–1.2 %, schedule 175 page = 1.7–5.4 mJ); 기존 '24 kHz는 하루 몇 %' (실제 13–42 %) 정정. 군더더기 줄여 12쪽
- 2026-12-04 07:53 [P6] X135 결과 (A9 E3, 기존 curve): P1 · P2 지지 — GLs가 R* 0.8에서 20/20, 0.9에서 19/20 station 5 % 이내 (나머지는 더 적음), D2p가 닿는 곳 모두 닿음. station별 표는 results/X135_sensitivity.md (공개 자료). 원고 한 문장; 12쪽
- 2026-12-04 07:54 [P6] A9: 명제 2 (읽기 하한) 문장에 가정 명시 (질의마다 연속 page 한 번 forward pass, page 한 번 읽기; run = 시작부터 마지막 답 page까지 살아 있는 forward 재귀). 12쪽
- 2026-12-04 08:56 [P6] 사실 정정: Powdermill WAV는 녹음 32 kHz, 배포 파일은 44.1 kHz (77 파일 모두). X131은 파일 rate (44.1 kHz)로 계산해 결과는 그대로; 원고 · 기록의 '32 kHz' 표현을 고침
- 2026-12-04 08:58 [P6] X136 규칙에 M6/P6 (위성 link 속도 2.4 kbit/s · 하루 몫 대비 답 byte) 추가, 실행 전 (사용자 질문)
- 2026-12-04 09:07 [P6] v4 firmware: DETECT tau bits [23:20] = st -> 02-algorithm 3.6.4 (hw_detect_range_stagger) dispatch (I1, defs RM_TAU_ST_LSB, 재생성). board (v4 bitstream SRAM 재적재, firmware UART 적재) E3 284/284 bit-exact 유지. x136.py selftest (streaming 기준 = lookback W=k 45/45, chunk 이동이 c(k) 보존) 통과
- 2026-12-04 09:12 [P6] X136 첫 실행 중단: k = 4.5에서 box 창 event 0 (streaming도 0–1) → k = 3.0 추가 (규칙 변경 기록), 재실행
- 2026-12-04 10:05 [P6] X136 결과: P1 · P2 · P3 · P6 지지 (board = 기준 720/720 요청, 공유 page 360/360), P4 (t_dev ±10 %, 최대 182 %) · P5 (파일 단위 재시작 0.73 % < 1 %) 불지지. J 계산이 한 방향 짝이라 1 초과 (k 4.5) 발견 → X137 (모든 J 1:1 재채점) · X136b (board 재실행, t_tx · event 위치) 규칙 고정. pairing.py (greedy = brute-force 최대 300/300)
- 2026-12-04 11:02 [P6] X136b 결과: P1' · P2' · P5' 지지 (bit 단위 720/720, 비 R 자정 ≥ 8,829 · 파일 중앙값 1,622), P3' 불지지 (1:1 J k 3.0: 0.9906 / 0.9766 / 0.9810), P4' 불지지 (계산 cycle 최대 12.4 %, 중앙값 3.0 %; t_tx가 t_dev의 89–92 %). X137: X129c/X134 1:1 값 같음 (0.9894, 0.9995), x127 OOM (8G) → 16G 재실행 예정. X136c (ε = 0.005) 규칙 고정 후 board 실행 시작. 원고: systems-study framing, 측정/모델 구분, future work (사용자 참고 의견)
- 2026-12-04 13:27 [P6] X136c 결과 (규칙 6c01341): Q1 · Q2 · Q3 지지. ε = 0.005에서 1:1 J 0.998–1.000 (k 3.0 · 4.5, Ts 512 / 2048 / 8192), board 실행분 240/240 bit 단위 일치, 읽기 ≤ q + L + st + 1
- 2026-12-04 13:27 [P6] X137 결과 (규칙 fc32932): Q1 (지진형 J 하락 ≤ 0.003) 7/7 지지, Q3 지지, Q2 11/12 불지지 — X131 음향 P1 0.9922 → 0.9834 (met → not met). X127 · X129c · X134 · X133 값 변화 없음, X131 struct 0.9937 → 0.9925, land 0.9910 → 0.9905
- 2026-12-04 13:27 [P6] X138 결과 (규칙 c6fbeea): X131 음향, ε = 0.005, 1:1 J 중앙값 0.9995 (최소 0.9981) → R1 · R2 지지. 원고: 신호 종류 절을 1:1 값으로 교체, C2 평가 절 (sec:eval:c2) 추가, Discussion 'read bound' 축약, 초록 · 결론에 C2 문장, 12 page 유지; supplement ledger에 X136–X138
- 2026-12-04 13:34 [P6] 가상 리뷰 A10 (IoT-J): reject 0.35 / major 0.50 / minor 0.12 / accept 0.03 (A9 추정 0.30/0.55/0.13/0.02와 비슷). 사실 · 일관성 지적 반영: 'four deployments' → 세 실험의 20 station (AACSE 두 묶음), X127 문장 1:1 표현, dial-up 0.09 % = 4 MB 몫 기준 명시, X135 문장, datapath 에너지 9.0–10.4 (gating) vs 10.2–11.8 (no gating) 구분, 74 J 출처 (27 kJ / 1년), firmware 에너지 출처 (nRF52840), 초록 mJ 값 'modelled' 표시, 등록 방식 한계 문장. 12 page 유지
- 2026-12-04 13:34 [P6] A10 미반영 (사용자 결정 또는 새 실험 필요): E1 '나중 설정' 동기 (θ 조회 시점 선택의 이득은 X132에서만), E5 외부 등록 (OSF/Zenodo, 외부 공개 → 사용자 승인 필요), E6 envelope 기반 truth 순환성 · station당 표본, E7 접속 · 에너지 model, 재질의 빈도 민감도 (원고에 'report sensitivity'라 썼으나 없음)
- 2026-12-04 13:38 [P6] X139 첫 실행 OOM (12 GB, Pool 2) → 20 GB로 재실행 (다른 job 없음). 원고: q+L+s+1의 +1 = filter history page 명시 (A10 E4)
- 2026-12-04 14:20 [P6] A10 E1 · E3 반영 (사용자 승인): 초록 · 서론의 동기를 '기록 보관이 회수의 주 원천, 조회 시점 설정은 잡음 많은 새 station에서만'으로 좁힘; 측정/model 상태 표 추가 (W25N datasheet 인용); 공간 확보를 위해 평가 문단 축약; 음향 X131의 0.99 미달을 본문에 명시. 12 page
- 2026-12-04 17:06 [P6] X139 결과 (규칙 98fe3f6): SNR 10 S1 · S2 지지 (20/20), SNR 3 S1 불지지 (13/20, 이탈 7개 모두 X129b W1), S2 지지
- 2026-12-04 17:06 [P6] X140 결과 (규칙 4080289): T1 불지지 (7/8 = 0.88 < 0.90), T2 지지. ε = 0.005로 6/7 회복, WS74만 1.73. 탐색 해석: 같은 문턱에서 streaming 20/21, warm-up 19/21 — event 1개 차이가 recall 0.95 운영점을 한 문턱 단계 옮김 (각 문턱의 byte는 1 % 안). 원고: 규칙대로 byte 주장을 SNR ≥ 5로 한정, X139/X140 한 문장, ledger 추가. 12 page
- 2026-12-04 17:10 [P6] 가상 리뷰 A11: reject 0.35 / major 0.50 (A10과 같음; E1–E3 해결 시 0.10/0.35/0.43/0.12). 반영: C2 읽기 수 문장 오류 수정 (board 최대 = 명제 C의 q+L+s, history page 포함; '+1' 문장은 틀렸음), 초록에 SNR ≥ 5 한정, 서론에 같은 data 확인 · land P2 실패 · 고래 0.02 margin 실패 · L* 기준 0.62–1.66 % 명시, 회수 항목을 '기록 보관의 가치' (start policy와 무관)로 재구성, 154 µs 정의, 1 kHz 수치 구분, '7 of that set's 8'. 12 page. 미반영: E1 C2 board 비교 (연속 warm-up · sketch), E2 write-time log 기준선 (X132), E6 실제 NAND · protocol
- 2026-12-04 17:24 [P6] X142 결과 (규칙 X142 commit): P1 · P2 지지. 연속 warm-up은 겹치는 두 요청의 공유 page 답이 다른 조회가 ε 0.05, k 3에서 1.7 / 11.7 / 36.7 % (Ts 512/2048/8192), ε 0.005 Ts 8192에서 3.3 %. 반대로 streaming 대비 J는 연속 warm-up이 더 높음 (ε 0.05: 0.9955–1.000; schedule 0.977–0.991) — 원고에 그대로 적음. schedule의 추가 읽기 중앙값 0–3, 최대 s − 1. 원고: C2 절 한 문장, Discussion 'warm up longer' 문단 압축, related work 압축. 12 page
- 2026-12-04 17:55 [P6] X141 결과 (규칙 5af6810): Q1 불지지 — 새 Alaska 16 station에서 조회 0.929 = 배치 전 θ의 낮은 문턱 write-time log 0.929 (log 중앙값 47 entry/day, 0.4 KB). 원고: 규칙대로 초록 · 서론 · 평가 · 결론을 '회수 이득은 기록 보관에서, 재실행의 값은 재현성과 읽기 하한'으로 한정. ledger X141 · X142. 12 page
- 2026-12-04 18:00 [P6] 가상 리뷰 A12: reject 0.35 / major 0.50 (A10 · A11과 같음; E1–E3 해결 시 0.10/0.45/0.35/0.10). 새 지적 E2 checkpoint 격자 기준선 → X143 (model 하한, 규칙 46c2d9b): K1 · K2 지지 — C2 16.4 % (schedule 조회 11,000–35,000회분), C1 0.15 % (격자 안 θ에서는 checkpoint가 더 싸다, 원고에 그대로). 미발표 sketch 수치 문장 대체. 기타 반영: 그림 2 history page, 조회 수치의 station 묶음 명시, C2 44.1 kHz, 재시작 에너지 범위 뜻, 음향 하루 scan 18–57 %, raw 압축 문단 축약. 12 page
- 2026-12-04 19:27 [P6] X144 결과 (규칙 2400f61): E1 · E2 지지 — 규칙을 만든 data와 겹치지 않는 OBS 세 창 (AACSE W2, Blanco W1 · W2)에서 ε 0.005 J 중앙값 0.9998 (최소 0.998, 27 설정 모두 ≥ 0.95), ε 0.05는 0.990–0.995. 세 창의 요약 값이 같아 확인: station · event 수가 서로 다름 (streaming event 2.5–3.4 M). 원고: event 일치 문단과 서론에 한 문장, ledger X144. 12 page
- 2026-12-04 19:29 [P6] A12 E1 (이론 위치): 명제 opt 뒤에 overlap-save (m = L + 1, s = 1에서 schedule = L page overlap의 overlap-save, 연속 warm-up과 같은 q + L + 1)와 저장 상태 방식 (checkpoint 격자, 명제의 class 밖) 관계 명시. Lemma 증명을 supplement로 옮김. 12 page
- 2026-12-04 20:07 [P6] 공개: 사용자 결정 (Zenodo DOI, snapshot + rule commit hash 목록, 규칙 원문 유지)은 기록하되, 사용자 '지금 미리 하지 말고 나중에' → 원고 Data Availability 문장 원래대로 되돌림. 로컬 package는 tmp/release/ (gitignored)에 남겨 둠
- 2026-12-04 22:01 [P6] 가독성: Evaluation 안의 중복 'registered' 표시 25개 삭제 (절 첫머리의 규칙 문장으로 대체됨; 시점 · same-data · model 정보가 있는 표시는 유지). 58 → 33. 12 page
- 2026-12-04 22:04 [P6] X145 (규칙 dfb007b, 기술 통계): station-bootstrap 95 % 구간. ε 0.05에서 0.99 이상이라 쓴 J (X127 0.992 [0.987, 0.996], Kīlauea 0.990 [0.974, 0.998], X144 0.990–0.995)는 모두 구간이 0.99를 포함 (C1 flag) → 본문에 명시. ε 0.005는 모두 하한 ≥ 0.9992. acoustic 0.983 [0.981, 0.985]은 C2 flag 없음. struct는 unit 2개라 표기. 원고: J를 주 정확도 지표로 정의, 구간 삽입. 12 page
- 2026-12-04 22:10 [P6] A13 (reject 0.45 / major 0.43 / minor 0.10 / accept 0.02; 상위 3개 고치면 0.18 / 0.47 / 0.30 / 0.05). 바로 고친 것: 수치 불일치 (M 3.7–5.5, restart 비 '최소 8,829, 중앙값 11,480–16,088', X131 원본에 1:1 값 note), read 상한을 board 최대값이 정확히 맞춤으로, 표 뒤 문장 분리, Protocol · Messages 중복 합침, Lemma 짧게 · margin 근사 명시, slot 비용 (X85: slot당 430–740 LUT, ~135 FF; L* 12–22면 datapath 2–3배, firmware는 page당 recursion이 m에 비례) 이론 위치 문장에 추가. 12 page
- 2026-12-04 22:15 [P6] A13 가독성: 초록 325 → 248 단어 (IEEE 250 한도; SNR 범위가 실패 후 정해졌음을 명시, X144 0.9998 추가), 서론 항목 2의 3중 괄호 풀기 (ε 0.05 0.983–0.993, ε 0.005 0.9995–0.9999, 채택 경위). 12 page
- 2026-12-04 22:24 [P6] X146 결과 (규칙 7a47637): S1 · S2 지지, S3 관문 충족. BirdVox 녹음기 6대 (다른 site, 24 kHz, 녹음기마다 조회 20): ε 0.005 schedule J 0.9988–1.0000 (6/6), 연속 warm-up J 0.9983–0.9997; 연속 warm-up의 겹친 요청 불일치 ε 0.05 k 3에서 8.3–16.7 % (6/6), ε 0.005에서 0–3.3 % (4/6). ε 0.05 schedule J 0.981–0.992 (연속보다 낮음, AudioMoth와 같은 경향). 원고 C2 절에 한 문장 + checkpoint 비교 문장. 12 page
- 2026-12-04 23:41 [P6] 실행 기록: worker 4개 허용 (사용자). X150 board 실행을 X148과 병행 시작 → X120 (125 Hz × 21일) load에서 8 GB 상한 OOM-kill (그때까지 board 요청 96개 모두 bit-exact). 원리: sm16.load의 정점 메모리는 원래 rate × 일수에 비례 (125 Hz 21일 ≈ 8.4 GB) — 상한은 가장 높은 rate station 기준으로 잡는다. X148이 끝나면 X149와 X150 재개 (저장된 행은 건너뜀)를 각각 10 GB로 병행
- 2026-12-05 00:24 [P6] X148 결과 (규칙 fff1b25): P1 불지지 (9/11 = 0.82 < 0.90; G10B 1.059, WS74 1.736), P2 지지 (11/11). 압력 channel visible 지진 28개 (12/20 station, station당 1–10; 수직은 약 200) → 8 station 판정 불가, 나머지도 1–3개라 byte-at-recall 해상도가 1/n_truth (X140 원리). 원인 해석 · 다음: ARGUMENT 85
- 2026-12-05 00:47 [P6] X150 결과: P1–P5 모두 지지 (board 요청 460 bit-exact, 공유 page 일치, 읽기 ≤ q+L+s, ε 0.005 J 0.9985–1.000 (4/4), 자정 재시작 읽기 비 중앙값 124). 조회 23개 (압력 channel visible 지진이 적음). X149: X120에서 held-out θ 선택 실패 (다른 station에 truth 없음) → 구현 보완: 같은 규칙 (x122.choose_all on 다른 station), 다른 station 모두 truth 없으면 다른 deployment curves로. X116b 행은 그대로 두고 재개
- 2026-12-05 01:10 [P6] X149 결과 (규칙 2b5d3fb): 관문 A3 · B2 = 0 충족. A1 지지 (고정 시작 pick = streaming pick, 27/27), A2 지지 (연속 warm-up의 겹친 요청 pick 차이 0/27), B1 지지 (조각 합치기: 연속 warm-up은 station-day 7.9 % (33/420)에서 합친 목록 ≠ 한 번 받은 목록, 차이 event 중앙값 1 · 최대 5; 고정 시작 0/420)
- 2026-12-05 [P6] X151 결과 (규칙: experiments.md X151): A1 · A2 · B1 · B2 지지. 압력 channel 20개 · 창 4개 · 설정 27개, ε 0.005 J 중앙값 0.9992–1.0000 (최저 0.9954); 원거리 P 382개, 같은 sample pick 0.998, 검출 일치 0.9998. 원고 main_iotj.tex에 'Pressure channels' 문단과 서론 문장 추가, 발표 S11 · B17 반영. ARGUMENT 87 (85절의 M ≥ 5.5 표기는 5.0으로 정정)
- 2026-12-05 [P6] 가상 리뷰 A14 (reject 0.30 / major 0.55 / minor 0.13 / accept 0.02; 상위 3개 고치면 0.12 / 0.43 / 0.38 / 0.07). 새 실험 없이 반영: (1) X148 불지지 (압력 channel byte 시험 9/11, station당 visible 지진 1–3개)를 압력 문단 · 기여 2 · 한계에 보고, 초록의 byte 결과를 '수직 지진계'로 명시; (2) X149 (조각 합치기 7.9 % vs 0 %)로 일관성 절 교체, 초록 · 기여 1 · 토의 · 결론에 반영, Ridgecrest는 supplement로; (3) 범위 밖 (C2 정의 · kHz 비용 · 고래 · 새 · 육상 · second user 절 · Table I 육상 행 · 우고래 S2 기한)을 본문에서 빼고 supplement로; (4) 원거리 P를 검출된 경우로 다시 셈 (streaming 1,191 중 1,189, 모두 같은 sample, 추가 검출 0; 같은 행의 재분석으로 표시); Table III 154 µs (음향 X136b 기울기) → 142 µs (X150 중앙값); Lemma 지칭; label sec:eval:c2 → sec:eval:board; supplement ledger에 X148–X151. 초록 249 단어, 12 page, overfull 0. 하지 않은 것 (새 실험 필요): board를 원거리 P 조회로 재실행 (지적 5), 한계에 23 lookup 명시
- 2026-12-05 [P6] 가상 리뷰 A15 (reject 0.20 / major 0.55 / minor 0.22 / accept 0.03; 상위 3개 고치면 0.08 / 0.37 / 0.47 / 0.08; A14 0.30/0.55/0.13/0.02에서 개선). 새 실험 없이 반영: checkpoint 손익 방향 오류 수정 (X143: checkpoint가 schedule보다 싼 것은 하루 102–325 조회 '이상'; 설계 절 · 토의); 초록 최적성에 조건 (worst case, one-pass); board 조회 23/28 사유, X120 1개, ε 0.005 · T_s 8192는 host model만; X148 station당 visible 1–10 (중앙값 2); 원거리 P 1,191은 도달×설정 쌍, streaming 검출률 11.5 % (382 중 213); 수직 J 0.9995–0.9998; ε 채택 경위 통일; 다성분 7 station 측정; 조회당 에너지 ~0.1 J; X117b 재현 불지지로 정정 + ledger X114 · X117b; 범위 정리 잔재 (Related Work 고래 문장, Table I 고래 행, ρ_E 단위, Evaluation 정의에 압력 · 원거리 truth, supplement 근거만 남은 주장 3개, 미인용 bib 3개, supplement C1/C2 정의, Data Availability). 초록 ≤250, 12 page, overfull 0. 하지 않은 것 (새 실험): MERMAID MH 기록으로 같은 시험 (지적 1), R이 바꾸는 사용자 산출물 (지적 2), θ 독립 sketch 기준선 (지적 3b)
- 2026-12-05 [P6] X152 결과 (규칙 e0dc68c): 관문 충족 (X149 n_diff 재현 0 불일치, GLs catalog 변화 0). P1 지지 (CW 합친 3-station catalog가 다른 배치-날 8/84 = 9.5 %), P3 지지 (catalog 검출이 바뀐 지진 0). 단 8일 모두 X129bw1 (8 station, catalog trigger 중앙값 403/일, 대부분 잡음); 나머지 세 배치는 3-station trigger 중앙값 0/일. 원고: 일관성 절에 조건과 함께 한 문장, 기여 1에 한 구
- 2026-12-05 [P6] X153 결과 (규칙 4c01047, 자료 받기 전): 관문 충족 (빈 구간 NRS02 0.001, NRS04 0.000). A1 · A2 지지: ε 0.005 J 중앙값 NRS02 0.9998, NRS04 0.9998 (최저 0.9993, 0.9992), 설정 27개 모두 J ≥ 0.95; ε 0.05 0.9928, 0.9939. B는 판정하지 않음 (보이는 원거리 P 9개 = NRS02 6, NRS04 3 < 관문 20): 보고만, streaming pick 221/243 쌍, 고정 시작 같은 221개 같은 sample. 원고 (미리 정한 규칙): Evaluation 'Water-column hydrophones' 문단 ('moored' 명시), 기여 2와 abstract에 한 구, Table 등록 시험 행, 한계 문장 유지 + '계류 hydrophone 둘도 대신, 표류 · 깊이 변화 · 흐름 잡음 없이', Data Availability NRS. FLAC (22 GB)은 규칙대로 지우고 50 Hz npy만 둠
- 2026-12-05 [P6] 외부 리뷰 (사용자 제공: accept 0.05 / minor 0.25 / major 0.50 / reject 0.20) 반영, 새 실험 없이: (1) 'so what' → Table II를 대안 전체 (자정 재시작, θ grid checkpoint, write-time log 포함) 비교 표로 확장, Discussion 'What the schedule buys' (node가 query 상태를 갖지 않음 · 합치기 · 감사; checkpoint와 log는 배치 전에 정한 설정에서만 R; 단일 조회는 연속 warm-up으로 충분하다는 것도 명시), 'Beyond ocean nodes' (구조 조건, 정확도는 미시험); (2) write-time log 차이 (log는 자기 detector만, 다른 band · detector · 시정수 재질의는 기록이 필요) 기여 4에; (3) HW 역할 = 계약 (bit 단위 재현으로 방문 못 하는 node 감사; firmware도 같은 계약); emulator 한계 (답과 읽기 수는 page 내용과 schedule만으로 정해지므로 실제 NAND는 시간 · 에너지만 바꿈); (4) 가독성: 등록 시험 결과 Table (17행)을 Evaluation 앞에 두고 본문 괄호 속 예측 · 판정 문구를 덜어냄; supplement 전용 자료 출처를 supplement로 옮김 (bib 2개 제거), 재분석 문장 일부 삭제. 12쪽, overfull 0
- 2026-12-05 [P6] 프레이밍 (사용자 제공 외부 리뷰 2): R을 목표가 아니라 수단으로. abstract (유실 link → 무상태 복구 · 검증 → R → 최소 읽기, 자정 재시작 중앙값 124배 → 정확도 유지; 249단어), 서론 기여 앞 문단과 기여 1, System R 문단 ('R의 값은 신호의 bit가 아니라 protocol'), Discussion 'What the schedule buys' 축약, 결론 마지막 문장. ARGUMENT 88. 12쪽, overfull 0
- 2026-12-05 [P6] 가상 리뷰 A16 (3d21199 기준, 프레이밍 수정 전: accept 0.03 / minor 0.12 / major 0.50 / reject 0.35; 상위 3개 고치면 0.04 / 0.20 / 0.52 / 0.24). 새 실험 없이 반영: M3 abstract 최적성 범위 ('that does so'), M2 abstract · 결론에 압력 센서 byte 시험 불가와 수직 channel = proxy, '압력 channel' → 'hydrophones, pressure gauges'; M1 자정 · 매시 재시작 = stride가 하루 · 한 시간인 schedule, 설계 선택은 (L, m, s), 최소가 의미 있는 경우 (짧은 조회, 접촉당 많은 조회, kHz, read disturb); M4 기본 ε 0.005 명시, 기여 2의 0.9995 (선택 data) → 따로 둔 창 0.9998, 보드 L ≤ 15 (defs RM_L_MAX) 명시; M5 byte는 threshold 단계로 움직여 J가 더 세밀한 척도, ±60 s 창은 사용자 가져오기; M6 조회 · 순위 절 압축; M7 증명이 더하는 것 (결합 연산 없는 복제 run의 읽기 하한). 숫자: LA32 M 5.45 → 표 5.5, Table V 3-station bootstrap 구간 삭제, Table I 각주 범위, 27/28 지진, 보드 설정 10개/조회 (L = 22 둘은 host), 장치 시간 142 µs (출처 못 찾음) → X150 230행 최소제곱 약 7,500 cycle/read + 35,000/event (사후 적합), flash 0.17–0.53 %, datapath 2–4배, Prop 2 '1차 근사', checkpoint 12 word 설명, Table IV booktabs, supplement 참조 자리표시 수정. 12쪽, overfull 0
- 2026-12-05 [P6] 임팩트 · 프레이밍 (사용자: '명쾌한 프레이밍과 깔끔한 요약 도표'): Fig. 1 요약 그림 (figure*, 3패널: (a) 잃은 message 뒤 다시 받은 답이 다른 비율 연속 warm-up 7.9 % · catalog 9.5 % vs 고정 시작 0, (b) 조회당 읽은 page 중앙값 연속 warm-up 7 · 고정 시작 7.5 · 자정 재시작 1,417 (X150 276행), (c) J 중앙값과 최저, 압력 4창 + NRS 2 site; host/exp2/fig_iotj.py summary, 결과 파일에서 직접 읽음). 서론에 한 문장 펀치라인 + Fig. 1 참조. 제목을 발표와 같은 틀로 'One Answer per Page from the Fewest Flash Reads: Re-Running Recursive Triggers on Telemetry-Poor Geophysical Nodes'. 공간: 조회 그림 (fig_lookups, 시작 정책과 무관) 삭제, station별 byte 그림 (fig_obs_bytes, Table V와 같은 data) 삭제. 12쪽, overfull 0
- 2026-12-05 [P6] 142 µs 복원: A16 때 '출처를 못 찾았다'며 사후 적합 7,500 cycle로 바꾼 것은 잘못. 정의 = board 230행 (t_dev − t_tx)/reads 중앙값 / 50 MHz = 141.5 µs (deck spec.py에 기록돼 있었음). 원고 Table III와 board 문단을 142 µs (10–90 % 89–147 µs, UART 전송 제외)로
- 2026-12-05 [P6] X154 결과 (규칙 a0eb4bd, 자료 받기 전): 관문 충족 (블록 빈 구간 0.001–0.040; 762 파일 중 8개 다운로드 미완 → 규칙대로 mask, 재실행 안 함). A1 · A2 지지 (블록 6개 J 중앙값 0.9998–1.0000, 최저 0.9979). B 판정 가능 (보이는 P 53 ≥ 20; NRS04 처음 6주에 43개 몰림): B1 같은 sample 1.000, B2 검출 일치 1.0000, B3 1.0000 → 모두 지지. ε 0.05: 1.000, 0.9979, 0.9977. X153 창과 합치면 62개, 1,498 / 1,674 쌍. 원고 (미리 정한 규칙): Water-column 문단에 63일 블록과 pick 결과, Table 등록 시험 행, 기여 2, 초록 ('압력 센서와 계류 hydrophone에서 streaming의 원거리 P pick 2,689개 중 2,687개를 같은 sample에', 250단어), 결론, supplement ledger X154. FLAC (68 GB) 삭제, npy만 보관. 12쪽, overfull 0
- 2026-12-05 [P6] 가상 리뷰 A17 (dabbe45 기준: accept 0.02 / minor 0.10 / major 0.53 / reject 0.35; 상위 text 수정 뒤 0.03 / 0.17 / 0.57 / 0.23; 남은 reject 위험 = float 실자료 없음 (M3), 에뮬레이트 flash · link (M7), text로 못 줄임). 확인 후 반영: 자정 재시작 '최대 0.1 J' → X150 행 최대 1,907 page × (31+72.7) µJ = 최대 약 0.2 J (중앙값 0.15 J); 124×는 lookup별 비율의 중앙값 (Fig. 1(b) 캡션에 명시, 12 설정 중 2개 host만); 비용 절을 기본 ε 0.005로 재계산 (L* 22, s 11, 최대 34 read, flash 1.1 mJ + datapath 0.4 mJ, firmware 2.5 mJ, 하루 재질의 최대 33 read 추가; board 요청은 L ≤ 15라 더 넓은 field 필요); 'eight times' → 7.5배; kHz '수십 배' → 1 kHz = 25배; checkpoint 100–325 → 102–325 (supplement와 통일); 기여 2 문장 정리 (중복 구, 압력 · hydrophone pick 분리); 'lower' → 'fewer' (bytes); SBD 340 B message와 72 B 일일 몫 관계; X117b 반복 실험 실패 (fixed start lookup 0.84 vs streaming 0.89, 허용 0.02; warm-up 3 page = ε 0.05) 본문에 명시; R 문단에 원래 요청 재전송 대안 (요청마다 다시 읽고, 겹치는 요청 · cache · 부분 감사는 여전히 시작점 의존); 시작점은 기록에 의존해도 되고 (조용한 page 등) 기록이 주어지면 j의 함수이므로 명제가 기록별로 성립 (설계 절, 증명). 제목 (M1)은 사용자 결정이라 유지. Fig. 1(c) 계류 hydrophone = X153 + X154 84일 합산 (NRS02 0.9999 / 최저 0.9988, NRS04 0.9998 / 0.9979). 12쪽, overfull 0
- 2026-12-05 [slides] S11: 계류 hydrophone NRS02 · NRS04 (84일, ε 0.005) 추가, key 'On pressure sensors and hydrophones, …', side 원거리 P 같은 pick 해저 99.8 % (382) · hydrophone 100 % (62), '판정한 check 모두 충족' (X153 pick은 P 9개로 판정 안 함), B0 'Agreement' 2,687 / 2,689; LJH S11 대본 노트 갱신. 9:40, 42쪽
- 2026-12-05 [P6] 외부 의견 반영: Fig. 1(a) 캡션에 catalog 차이가 모두 잡음 많은 Alaska 8-station 창 (하루 중앙값 403 trigger)에서 나왔다는 맥락 추가 (X152). θ · ε 깨짐 지적은 확인 결과 PDF 문제 아님 (모든 font 내장, pdftotext로 θ 27회 · ε 25회 정상 추출; 인용된 'configuration 0', 'fraction of it'은 실제 본문 '(lowest configuration 0.9954)' 등). 12쪽, overfull 0
- 2026-12-05 [P6] IEEE IoT-J 양식: 원고 · supplement를 pdflatex (latexmk -pdf)로 빌드해 IEEEtran 기본 Times (Nimbus Roman) 적용 (xelatex는 Latin Modern으로 대체됐었음). 본문 12쪽 · supplement 4쪽, overfull 0, 오류 0, 미정의 참조 0, 모든 font 내장. tex 머리에 빌드 방법 주석
- 2026-12-06 [P6] 결론의 'lower on the twentieth' → 'fewer' (bytes, 기여 2 · 초록과 통일). block diagram prompt 갱신본 tmp/1206-block-diagram-prompt-iotj.md (tmp/는 git 제외)
- 2026-12-06 [slides] HJJ 대본: 발음 쉬운 말로 (statistics → the averages, multiple → round down to a step, re-warms → warms up again 등), 짧은 문장 · 원어민식 연결어, 장마다 화면 단서와 다리 (마지막 문장이 다음 장 첫 문장을 부름) + 한 단어 고리, 숫자 읽는 법 · 강세 메모. S02 숫자를 화면 ev와 맞춤 (8 / 1,417 → 6~11 page). 평균 141 wpm (4:05)
- 2026-12-06 [slides] HJJ 대본 S20: 선행 논문 저자 이름 (Belletti, Nehab) 대신 'the first one / the second one' (이름은 화면 캡션)
- 2026-12-06 [slides] 조교 공지 (12/16 수 09:30, 팀당 8분, 초과분 미평가, FPGA 영상 권장) → slides/final_v2/NOTICE_1216.md. 본편 9:40 → 7:30: S15를 backup B22로, 장마다 시간 축소 (S01 15, S03 30, S05 30, S04 25, S18 25, S19 25, S20 25, S06 30, S02 25, S07 25, S08 25, S09 25, S21 20, S10 40 (영상 20 s), S11 25, S12 25, S13 20, S14 15). HJJ 대본 3:20 (분당 약 131단어, 시간 밀릴 때 줄일 곳 · 발표 시작 기준 checkpoint), LJH spec 시간 · S10 영상 Must · 안전장치 (S13 시작 7:15 넘으면 key만). 영상 계획 VIDEO_PLAN.md (20 s, board + terminal, PDF 발표라 player 전환 권장, 정지 장면 예비)
- 2026-12-06 [slides] FPGA demo script host/exp2/demo_video.py (X150 절차, lookup 하나 + 겹치는 두 요청, 큰 글씨 출력). board 실행: GB220 M3.4, 2 page lookup, 10 page 읽기 1.4 ms, BIT-EXACT YES, 공유 page 같은 답 YES. VIDEO_PLAN · LJH spec S10에 반영
- 2026-12-06 [slides] HJJ 대본을 '화면을 읽으며 말하는' 구조로: 장마다 읽는 순서 ①②③ (위 → 아래), 굵은 글씨 = 화면에 그대로 있는 단어, 외울 것은 순서와 연결어뿐 (연결어 모음 표). 화면 글자도 대본에 맞춤: S07 그림 'down to a multiple of s' → 'then down to a step of s', S09 상자 'Statistics' → 'Averages' (B12도), S08 ev 're-warms' → 'warms up every page again'. S20은 줄 이름 (Warm-up blocks, Carried state)으로 가리킴. 3:20, 분당 약 131단어
- 2026-12-06 [slides] S07: L, s 식을 빼고 (아래 줄이 파란 선에 겹침, 왜 필요한지 설명 없이 나옴) 'Why back L pages? / Why a step of s?' 두 줄로 바꿈. 식은 새 backup B23 'Where do L and s come from?' (HJJ, paper Prop. 1-2)로. footer에 'Formulas: Backup 23'. HJJ 대본 S07도 맞춤
- 2026-12-06 [slides] S07 'why'를 그림으로 (s07_why: 왼쪽 cold start 오차가 page마다 줄어 L page 뒤 ε 아래, 오른쪽 매 page 시작 5 run vs s = 2 시작 3 run = 3 saved state; Prop. 1, 2). 이전 문장 'step of s → 같은 시작점'은 틀린 이유라 고침 (같은 시작점은 c(k)가 k만의 함수라서, s는 동시 run 수를 m 이하로). S19 이전 상태 강조를 파랑 글자 → 노란 칸 (FFD966). ℓ · 아래첨자를 slide 글자에서 빼고 정의 줄을 xelatex 그림으로 (s19_defs, b23_defs, 본문 글꼴 Malgun), 그림의 ℓ은 mathtext. S19 footer의 T_ℓ 제거. HJJ 대본 S07 · S19 맞춤 (S07 약 55단어)
- 2026-12-06 [slides] S19 위쪽을 한 줄 그림 (s19_top: 식 + 대본과 같은 세 줄 'a, ℓ: short and long averages of energy e', 'event when a is over k times ℓ', 'highlighted: the previous state, so it remembers the past')으로 가운데 정렬. S07 규칙 줄에 's = 2'의 뜻 ('one every s = 2 pages, so each page warms up 4~5 pages'). 대본 S19 맞춤, S19 0:30 · S02 0:20 (합 3:20 그대로, 본편 7:30)
- 2026-12-06 [slides] 배치 규칙 하나로 통일: 본편 각 장의 내용 묶음을 key 줄 아래 (1.98 in) ~ 맨 아래 문장 위 (6.3 in, 문장 없으면 6.8 in)의 세로 가운데에 둔다 (그림은 투명 여백을 뺀 실제 범위로 잼, make_placeholders.centre_content). 넘기는 말: 본편 오른쪽 아래에 16 pt 회색 'Next: …' (spec.NEXT), 담당 태그는 오른쪽 위로. S07 그림 높이 줄임 (3.35 → 3.1, why 1.75 → 1.6). HJJ 대본 · LJH spec에 Next 안내
- 2026-12-08 [slides] FPGA 영상 (정진님 녹화, media/fpga_demo.mp4, 13.8 s, 2배속)을 PDF 안에 넣음: S10 왼쪽에 마지막 장면 정지 그림 + PDF Screen annotation (Rendition, 장 열리면 재생, 클릭하면 다시), 같은 mp4를 첨부파일로도 (embed_video.py, qpdf JSON update). 확인: qpdf --check 통과, 첨부 mp4 md5 = 원본, 내부 링크 64개 유지. 덱은 PDF만: pptx는 임시 폴더 중간 파일, 저장소에서 삭제. S10 오른쪽은 표 자리 (지환님). 문서의 20초 → 14초
- 2026-12-08 [slides] demo 영상을 발표 맨 끝으로: S14 (결론) 아래 '▶ Demo: the board running (14 s video)' YouTube 링크 (spec.DEMO_URL, 정진님 업로드 후 입력; 시험 주소로 PDF 링크 확인), S10은 영상 마지막 장면 정지 그림. PDF 안 영상 내장 (embed_video.py) 제거. 시간 S10 40 → 25, S14 15 → 30 (본편 7:30 그대로). LJH spec (S10 말, S14 demo, 7:20 넘으면 영상 생략), HJJ 대본 S21 끝 문장 'Jeehwan will now show the board results.'
- 2026-12-08 [slides] demo 링크 주소 입력: https://youtu.be/BmwdzA1iSO8 (spec.DEMO_URL). PDF S14 링크 확인 (URI 1개)
- 2026-12-08 [slides] 발표는 조교님 컴퓨터 (인터넷 됨, 로컬 mp4 못 씀): LJH spec · VIDEO_PLAN에서 로컬 mp4 예비책 삭제, 링크 실패 시 S10 그림으로
- 2026-12-08 [slides] 8분 안이면 되므로 본편 목표 7:30 → 7:45: S07 25 → 30, S20 25 → 30 (가장 빠르던 두 장, 분당 약 126 · 122단어), S14 30 → 35 (YouTube 여는 시간). 정진 3:30 (끝 5:35), 점검 시각 · LJH 안전장치 (S13 7:05, S14 7:25) · NOTICE · VIDEO_PLAN · 카톡 txt 맞춤
- 2026-12-08 [slides] S07 · S08 · S21을 같은 예시 (L = 4, s = 2, m = 3)로, 순서는 말 → 예시 → 식: S07 그림 (page 8: 4 page 뒤 4, page 9: 5로 갔다 시작점 4로 내림, 시작점 음영, 두 query) + 세 단계 글 + 'As a formula: c(k)' (s07_steps), why 그림 (s07_why) 삭제. S08 예시 (pages 9~12 질의가 읽는 3~12: s = 2 (4 내림, 3 filter history) + L = 4 + q = 4 = 10, 논문 Fig. 2와 같음) 뒤에 'In general: pages read ≤ q + L + s' (Malgun 글꼴). S21 그림 위 'A run lives L + s = 6 pages; one starts every s = 2 pages → m = 3 slots', page 13 점선 (run 8, 10, 12, assert). HJJ 대본 S07 · S08 · S21 맞춤
- 2026-12-08 [slides] HJJ 대본 영어 점검: 문법 · 원어민 말투 · 발음 (as many pages, the list we ask for again, The trigger fires when, P/C/T is for, the firmware, Each page takes, Carried state: starts from where the block before it ended 등). 장마다 분당 120~149단어
- 2026-12-08 [slides] PACT 위치 표시 (왼쪽 위 P A C T, 지금 글자 채움; S07 P, S12 A, S08 C, S09 · S21 · S10 T, spec.PACT_OF). 화면 글자를 대본에 맞춤 (S19 'the trigger fires when', S20 'starts from where the block before it ended', S06 'the list we ask for again', 'as many pages', S02 'built in hardware', S07 'Go back', 'Then round down', S08 ev 'needs 256 reads; two need 69', S21 'Each run lives …; a new one starts …', 'firmware loads a slot'). S08 예시를 두 질의로 (8~11: 4 + 4 + 1 = 9, 9~12: 4 + 4 + 2 = 10, 'L = 4, s = 2 fixed': L, s는 질의마다 바뀌지 않음). HJJ 대본: 장마다 읽는 순서 + '외울 말' (화면에 없는 말)만, 외울 말 모음 표. 시간 S06 30 → 25, S08 25 → 30 (합 그대로). make_hjj_figs.py에서 잘려 나간 tex_png 복구 (함수 목록 HEAD와 대조)
- 2026-12-09 [slides] PDF를 LibreOffice로 다시 뽑음 (지환님 8829185는 PowerPoint로 뽑았음). LibreOffice에서 넘치던 B0 목록 줄 간격만 줄임 (space_before 8 → 5 pt, space_after 2 → 0 pt). 내용 변경 없음
- 2026-12-09 [slides] HJJ backup 채움: B1 (page-local vs warm-up: S19 Gorda, Alaska 2.76×, Cascadia 0.69, Lemma), B2 (continuous warm-up · midnight · fixed start: 33 of 420 vs 0, 9.5 % catalogs, 0 of 27 picks), B3 (checkpoint grid 48 B/page/setting, 102~325 lookups/day, X143), B12 (datapath passes, X85 slot LUT/FF), B13 (firmware: c(k), slot, keep, 6,506 vs 6,079 cycles; alternatives), B23 (빈 상자 → L = 22, s, m 문장). BACKUP_NOTE를 owner와 무관하게 표시
- 2026-12-09 [slides] HJJ 대본 영어 · 발음 점검: 조각 문장에 동사 (S19, S20, S06, S07, S08, S09, S21), 'a hundred twenty-four times', 발음 메모 (ℓ vs L, 두 k, MCU, certified, page-aligned). Q&A: backup 답변 대본 (B1, B2, B3, B12, B13, B20, B21, B23; 지환님 backup은 넘김). 장마다 분당 124~152단어
- 2026-12-09 [slides] 넘김 말: 정진 시작 'Thanks, Jeehwan.' → 'Now, let's start with how a trigger works.' (S19, 'so it remembers the past' 중복 빼서 분당 146), 정진 끝 → 'Now, Jeehwan will show our board results.' (LJH spec S10 Must도 맞춤)
- 2026-12-09 [slides] 제목 · 첫 문장: S19 'Background: How a Recursive Trigger Works', S07 'P: Page-Aligned Starts', S08 'C: Certified Fewest Reads', S09 'T: Triggers in Hardware', S21 'T: Slots Keep the Runs'; S06 key 'Observed:' 뺌. HJJ 대본 장마다 첫 문장 = 화면 글 그대로 (제목 또는 key). 장마다 분당 122~152단어
- 2026-12-09 [slides] S08 합계를 그림 순서 (왼쪽부터 start step, warm-up L, asked q)로: 1 + 4 + 4 = 9, 2 + 4 + 4 = 10; 대본도 'one plus four plus four'
- 2026-12-09 [slides] S08: s, L, q에 진한 색 하나씩 (s #CC6677, L #1F3081, q #117733; S07 화살표와 같은 색), 칸 · 합계 숫자 · 범례 · 식에 똑같이. 식 순서를 그림 순서로 'pages read ≤ s + L + q', 대본도. (편집 중 tex_png가 또 잘려 나가 HEAD에서 복구, 함수 목록 대조)
- 2026-12-09 [slides] s, L, q 색 · 순서를 덱 전체에: tex 그림에 \cs \cL \cq (S07 단계 · 식, B23 식, S08 식), S21 그림 warm-up (L) 남색 · 답 (s) 빨강, firmware ▼와 page 13 선은 검정; 식 순서 s + L + q (S08 key, B1~B3 표, B16 Reads 줄 순서만, 내용 그대로). 지환님 장은 B16 (공동) 한 줄 순서만
- 2026-12-09 [slides] B24 'What is a run?' (HJJ): run 4 · 6 · 8의 warm-up, 답하는 page, slot 표 (L = 4, s = 2, m = 3) + 문장 세 줄. S21 footer 'What a run is: Backup 24 · slot of run c: (c / s) mod m', S07 footer 'Backup 23'과 S21 'Backup 24'에 링크. B0 줄 간격 0.9. 대본 Q&A에 B24 답
- 2026-12-09 [slides] B25 'What do s, L, q and m each do?' (HJJ): 기호마다 무엇 · 무엇으로 정해지나 · 무엇을 주고 무엇이 드나 (s: slot으로 정해짐, 더 읽기 최대 s; L: time constant와 ε; q: 질의, 유일하게 바뀜; m: slot, LUT 430~740, 한 번만 읽기 68 vs 256) + 'slot은 한 run의 상태 → page 한 번 읽어 모든 run에', 's가 크면 slot 줄고 읽기 늘어남'. S08 footer → Backup 25 링크. B0: 열을 Method + Prior work / Parts + Evidence로, 줄 간격 0.84. 대본 Q&A B25
- 2026-12-09 [slides] backup 2장 추가: B8 'What does bit-exact mean?' (비교 대상: event의 page · sample · 값, 460/460, 겹친 page 230/230쌍, 284/284; Q.16; J와의 차이), B9 'How general is it?' (보장은 신호 무관 · 정확도는 float 같은 신호만, 시험 안 한 것). backup 번호를 주제 순서로 다시 매김: Method B1~B6, Evidence B7~B15, Prior work B16~B18, Parts B19~B25, Key numbers B26~B27 (옛 → 새: 23→4, 24→5, 25→6, 4→7, 5→10, 6→11, 7→12, 9→13, 19→14, 20→15, 8→16, 21→17, 22→18, 10→19, 18→20, 11→21, 12→22, 13→23, 14→24, 15→25, 16→26, 17→27). 링크 · footer · 대본 · LJH spec · PPT_SPEC 참조 모두 새 번호. 지환님 backup 내용은 그대로
- 2026-12-09 [slides] S03 그림: 'Whale calls' (고래 icon)를 'Ocean sound' (수면 파도에서 내려오는 소리)로 바꿈. 지환님이 바꾼 S03 표 (Earthquakes, ocean sound, etc.)에 맞춤. PDF 다시 만듦
- 2026-12-09 [slides] submit/final_16.pdf: 제출용 PDF (slides/final_v2/final_v2_placeholders.pdf a1f3d44와 같은 파일)
- 2026-12-10 [slides] backup B7 'Why are two slots nearly enough?' 추가 (X85: slot 1 = 256/448, 2 = 69/75, 3 = 68/72, 4 = 67; 두 slot이면 page를 한 번만 읽음 — 한 run이 답하는 s page에서 다음 run이 warm-up; run은 상태를 공유하지 않고 읽은 page만 공유; slot 3 이상은 round-down L / (m − 1)만 줄임). 옛 B7~B27 → B8~B28. B0 목록 간격 0.8, 시작 1.82 in. 대본 답변 (왜 3 slot인가 포함). submit/final_16.pdf 갱신
- 2026-12-10 [slides] B7을 'When do slots save reads?'로 바꿈: slot은 연속된 page를 묻는 질의에서만 이득 (X85 L = 3: 1 page 4/6/5/4, 64 pages 256/69/68/67); board lookup은 1~2 page (X150: q = 1 100건, q = 2 130건), scan은 연속 page 다수. 대본 답변 수정. submit/final_16.pdf 갱신
- 2026-12-10 [slides] S08 본문: 아래 문장 'On a 64-page scan, one saved state reads 256 pages, two 69; a one-page lookup needs one.' footer 'Chart: 64-page scan, L = 3 · roles: Backup 6 · lookups: Backup 7' (Backup 6, 7 각각 링크; footer 안 'Backup N' 조각마다 그 backup으로 가게 링크 코드 일반화). 대본 ④ 수정. submit PDF 갱신
- 2026-12-10 [P6] 논문 (IoT-J): slot은 여러 page 질의를 위한 것임을 명시 (한 page 질의는 run 하나: slot 1개로 L + 1 page, 가장 적음; q page 질의에서 slot 1개는 겹치는 run의 page를 다시 읽고, slot 2개면 page마다 한 번; q = 64, L = 3에서 slot 1~4개 256/69/68/67 (X85); slot 2개 이후는 round-down만 줄어듦; interval query (board lookup 1~2 page)는 R을 위해 schedule이 필요하지만 slot은 거의 필요 없고, slot은 연속 page re-query용). board 문단에 'requests of one or two pages'. 12쪽 유지
- 2026-12-10 [slides][P6] 질의 모양의 근거를 밝힘: B7 넷째 줄 'Known float requests: 240 s, about 5 pages; scans are assumed (no request logs).' (m = 4 행은 footer로: 4 slots: 4, 67), 대본 B7 답변에 추가. 논문 Limitations: re-query 빈도와 연속 page 질의 빈도는 가정, request log 없음, 알려진 float 요청은 짧은 구간 (240 s, 약 5 page at 40 Hz); slot 문단 끝에 '빈도는 모름 (Limitations)'. 12쪽 유지. submit PDF 갱신
- 2026-12-10 [slides][P6] slot 3개의 이유를 연속 page 질의에 묶음: S21 아래 줄 'Slots serve scans of many pages; three add 7 % cycles per page, L + 1 would be 2~4× larger.', footer 'What a run is: Backup 5 · when slots pay off: Backup 7' (링크 둘), 대본 S21에 'Slots serve scans of many pages.' 한 마디. 논문 slot 문단: 'We build three slots for those re-queries: at L* = 22 ... 22 to 11 pages per query, for 429 LUTs; a fourth would save three more pages; for one-page queries alone a single slot would do.' 12쪽 유지. submit PDF 갱신
- 2026-12-10 [slides][P6] 어떤 상황에서 이득인지 명시: slot 하나 = run 하나, run은 겹칠 때 (요청 page가 L + s 안으로 인접)만 읽기를 나눔, 흩어진 page는 slot 수와 무관. B7 'When does our design help?' (질의 모양별: 한 page 4/6/5, 흩어진 k page 4k/6k/5k, 인접 64 page 256/69/68; same answer 모두 yes; 알려진 float 요청 약 5 page, scan은 가정). S08 아래 줄 'On 64 adjacent pages ...; one page needs one.', footer 'Chart: 64 adjacent pages · roles: Backup 6 · when: Backup 7'. S21 아래 줄 'Slots help only for adjacent pages, whose runs overlap; scattered pages gain nothing.' 대본 S08 ④, S21 ②, B7 답변. 논문 slot 문단: 'The slots serve queries over adjacent pages: a slot holds one run, and runs share reads only where they overlap, so pages more than L+s apart ... each need their own run whatever m is.' 12쪽. submit PDF 갱신
- 2026-12-10 [slides][P6] 검토: '인접 page에서만 slot 이득'을 B6 (주석, m 행, footer)에도 넣음. S08 아래 줄 'On 64 adjacent pages, one saved state reads 256 and two read 69; a single page gains nothing.', S21 아래 줄 'Slots help only on adjacent pages, where runs overlap; scattered pages gain nothing.' 대본: 굵은 글씨가 화면 글과 같은지 자동 대조 (남은 차이는 그림 속 글자와 숫자 읽기뿐), S20 'two pages', S07 "that's / there's … here", S21 'lives for', 'as at page thirteen' 삭제, 아래 줄을 ③으로 읽음, 넘김 말은 굵게 하지 않음 (화면에 없음); 발음 메모 adjacent, overlap, scattered. 시간: S20 30→25 s, S21 20→25 s (S21 180→130 wpm), 본편 7:45 그대로, 시간 점검표 3:25 / 5:10. 논문 'consecutive' → 'adjacent' 통일. submit PDF 갱신
- 2026-12-10 [slides] S02 그래프: x축 이름 'Where the warm-up starts', 둘째 줄 'dot: one query · line: median' (옛 'dot: one lookup'), footer 'Chart: 276 queries = 23 earthquakes × 12 settings'. 대본 S02에 그래프 읽는 법과 124 vs 177 메모. submit PDF 갱신
- 2026-12-10 [slides] S02 그래프: 범례 (점 = one query, 선 = median)를 그래프 안 왼쪽 위 상자로 분리, x축 아래에는 축 이름 'Where the warm-up starts'만, y축 'Pages read (log)'. submit PDF 갱신
- 2026-12-10 [slides] 오른쪽 위 표시에서 담당자 이름 (HJJ, LJH, Joint)과 장 번호를 지우고 본편은 시간만 (예: 0:30), backup · B0 · key numbers · References는 표시 없음. PPT_SPEC 갱신. submit PDF 갱신
- 2026-12-10 [P6] 논문 (IoT-J): 독립 리뷰 A18 (tmp/me/paper/1210-rev-A18-iotj.md, major) 중 새 실험 없는 것만 반영 (24곳). M1: 서론에 'float에서 read bound는 energy보다 predictability; 어떤 fixed start든 R; 최소는 read를 세는 곳에서 의미'. M2: 7.9 %가 ε 0.05 (등록 규칙)이고 low-threshold 후보뿐, pick 불변임을 초록 · Fig. 1 · 기여 1 · VI 절 · 결론에 명시. M3: 전체 재요청과 trailer에 state를 싣는 방식 (약 40 B, SBD 하루 몫의 절반)을 Queries 절에서 비교 (한 요청만 복구, 겹치는 요청 · cache · 다른 사용자의 감사는 여전히 시작점에 의존). M4: 감사는 raw page로, 회수 후 또는 표본 (entry당 최대 L+s+1 page). M5: bound는 긴 질의가 정함, (L,m,s)는 deployment 전체에 하나, 3 slot은 one-page lookup 최악 읽기의 1/4, 하루 re-query의 0.26 %. M6: 기여 2에 수렴 확인임과 X117b 실패 (0.84 vs 0.89). M8: sky130 PDN short · IR drop 미분석 · not signed off; 284/284는 합성 신호, 4,678은 ECG/EEG. 숫자: 382 → arrivals, datapath 10.2–11.8 → 10.5–12.2 µJ (X103), Table III station set, 124배 출처 절, 'at the reads of' → 'within s−1 reads of', 초록 최적성 조건 (L warm-up, m runs), 430–740 LUT 합성 변동. 12쪽 유지. 안 한 것 (새 계산 필요): X149 ε 0.005 재계산, token 방식 계산, board L=22; supplement 등록 순서 열, Lemma 이동 등 구조 변경
