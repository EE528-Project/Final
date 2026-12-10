# Final 발표 v2 형식 규칙 (12/16, 10분, 영어) — 2026-12-05

- **형식:** HJJ의 NQE402 기말 발표 (2026-12-04, 10분판)와 같은 형식이다
- **발표자 나눔 (HJJ 12/5, proposal과 같은 방식):** 문제 정의 · 시스템 정의 · 선행연구 (LJH) → 펀치라인과 설계 (HJJ) → 평가 (LJH). 담당 · 시간 표는 `SLIDES.md` 1절, 작업 규칙은 `slides/proposal/README.md` 2절
- **slide별 spec은 `SLIDES.md`에 있다.** `spec.py`에서 생성되므로 SLIDES.md를 직접 고치지 않는다
  - 생성: `python3 slides/final_v2/make_placeholders.py` → `final_v2_placeholders.pdf` (PDF만, 12/8부터 pptx는 임시 폴더의 중간 파일), `SLIDES.md`
  - 줄바꿈 점검: `python3 slides/final_v2/check_fit.py`
- **이미 있는 규칙은 여기서 반복하지 않는다.** 아래 문서를 그대로 따른다:
  - `slides/proposal/README.md` 1–3절: CAMEL template, 맑은 고딕 20 pt 이상, slide 하나 = 메시지 하나, 작업 규칙 (pptx는 한 번에 한 사람, 카톡 알림, `[slides]` commit), 담당 표시 shape, 제출 전 확인
  - `slides/final/FIGURE_STYLE.md`: 그래프 (Origin 형식), 다이어그램 (Visio 형식), 색, 자동 검사
  - `slides/final/TERMS.md`: 공개 용어
- **이 문서에는 위 문서에 없는 나머지 규칙만 둔다** (NQE402 형식에서 온 것)
- **근거:**
  - 논문 `paper/journal/main_iotj.tex`, 논증 `paper/journal/ARGUMENT.md`, 결과 `results/*.md`
  - 범위는 MERMAID float가 재는 신호다 (ARGUMENT 83). 다른 신호의 결과는 slide에 넣지 않는다

## 1. 구성

- **순서 (HJJ 12/5):**
  - LJH: 문제 (S03) → 시스템 두 단계 (S05) → 선행연구 1: 현장 시스템도 두 단계다 (S15) → 다시 돌리기의 다섯 요구 ①–⑤, 그중 셋이 service level (S04) → 선행연구 2: 다섯 요구에 대한 선행연구 표 (S18)
  - HJJ: background 두 장. S19 How a Recursive Trigger Works (12/9 제목 바뀜) (실제 해저 압력 기록, Gorda 2014-02-21 M3.1: warm-up한 STA/LTA는 지진만, 180 s에서 바로 시작하면 지진 전에 거짓 event, 그림에 'false event'와 'quake' 표시) → S20 Two Prior Fixes (page 줄 세 개와 줄마다 한 문장 설명: Belletti 2015 warm-up 블록, Nehab 2011 상태 넘기기, float의 짧고 겹치는 조회. S07 schedule 그림과 같은 모양이라 어디가 달라지는지 비교된다. 세부 차이는 B18) → 관찰 (S06 Observation: The Start Matters) → 우리 답 (S02 Our Answer, 남은 두 요구 ④ ⑤를 닫는 펀치라인) → 설계 (S07 Warm Up from a Fixed Page, 읽기 하한, datapath S09, slot 동작 S21)
  - LJH: 평가 (board → streaming과 같은 event → 이어 붙인 답) → 무엇을 얻나 → 결론
- **선행연구와 차별점 (12/5, 내용은 HJJ가 만들고 LJH가 발표):**
  - S15 Prior Work: Two Stages in the Field — 표 System / Stage 1 on the node / Stage 2 on shore (MERMAID, 고래 buoy, 화산 망). 두 단계 구조가 우리가 고른 것이 아니라 현장의 구조임을 보인다. 끝 문장: Stage 1 설정은 위성으로 바꾸지만 알고리즘은 배치 전에 고정된다
  - **본편은 표가 아니라 문장으로 보인다** (표는 한 번에 정보가 많고 축약되어 거부감을 줄 수 있다, HJJ 12/5). 표는 backup B8에 둔다
  - S04 What a Re-run Must Do — 시스템에서 생기는 요구를 문장 다섯 개로 나열한다: ① 새 설정으로 다시 돌리기, ② link에 맞는 것만 보내기 (S2), ③ streaming과 같은 event (S1), ④ page마다 같은 답 (R), ⑤ 가장 적은 읽기. 이후 장은 이 번호로 부른다
  - **흐름: 문제 (요구 ①–⑤) → 선행연구가 덮은 것 → 관찰 → 덮이지 않은 gap → 펀치라인**
  - S18 What Prior Work Covers — 같은 문장 다섯 개를 다시 보이고, 각 문장 아래에 관련 연구를 작은 글씨 (14 pt) 한 줄로 나열하며, 선행연구가 덮은 문장 (①–③)은 연한 회색으로 바꾸고 오른쪽에 덮은 연구를 적는다. 남은 문장 (④, ⑤)은 남색 굵게 둔다. footer의 'Backup 17'을 누르면 표로 간다
  - S06 Observation: The Start Matters (HJJ) — 우리 측정으로 본 현상 두 문장 (→ ④ 겹치는 요청이 같은 page에 다른 event를 돌려줌, → ⑤ 자정 재시작은 맞지만 읽기가 훨씬 많음), 각 문장 아래 작은 글씨로 측정 조건과 숫자, 그 아래 그림
  - (12/5) S17 Where Prior Work Stops는 S02와 메시지가 겹쳐 S02에 합쳤다: S02 세 상자 중 둘째 · 셋째에 ④ · ⑤ 번호를 붙여 남은 두 요구를 닫는다는 것을 보인다
  - (12/5) S21 ③ Datapath: Slots Keep the Runs (HJJ, 0:25) — SoC 과목 발표라 HW 비중을 올린다. 왼쪽: state slot × page 그림 (S07과 같은 L 4, s 2, m 3; 빨간 표시 = firmware가 시작 상태를 load, 그 밖에는 keep bit가 유지; 연한색 warm-up, 진한색 답). 오른쪽 표: LUT / FF, slot 하나당 LUT, page당 cycle (3 slot 6,506 vs warm-up 없음 6,079), bit-exact 284/284, sky130 면적. 근거 줄: 3 slot은 cycle 7 % 증가, slot을 warm-up page마다 두면 (L + 1) 2~4배
  - (12/5) S13 제목 줄을 긍정형으로: 'Reads are known before each query; a full-day scan costs at most 2 % of energy.' (이전: 'buys predictability, not energy')
  - (12/5) 페이지당 시간은 142 µs로 통일 (B20의 154 µs 정정; 정의 = (t_dev − t_tx) / reads의 중앙값, board 230행)
  - **요구 · 관찰은 짧은 구 + 작은 시스템 지도다** (HJJ 12/5): 완전한 문장 대신 'Re-run with new settings', 'Fit the link', 'Same events as streaming', 'One answer per page', 'Fewest reads'. 각 구 왼쪽에 S05 시스템 그림을 작게 줄인 지도를 두고, 그 요구가 속한 부품을 채운다 (① 새 설정 → ② Flash log · ⑥ Shore query, ② link → ⑤, ③ streaming과 같은 event → ③ Datapath, ④ page마다 답 하나 → ②, ⑤ 가장 적은 읽기 → ② · ③). S04에서는 구 아래 작은 글씨로 'Where: …' 부품 이름을 적는다. 같은 요구는 S04 · S18 · S06에서 같은 구 · 같은 지도로 부른다. key line만 완전한 문장이다
  - 연한 회색 (#A6A6A6)은 S18의 '덮인 요구'에만 쓴다
  - 문장 아래 참고문헌 · 측정 줄 (14 pt)은 그림 출처 줄과 함께 20 pt 규칙의 예외다 (HJJ 12/5)
  - 표의 각 칸은 원문에서 확인한 것만 쓴다. 인용과 쪽은 `spec.py`의 `src`에 둔다 (PDF는 `tmp/me/paper/refs/`)
  - slide에 novel, first, unique를 쓰지 않는다. 'In the works we examined …'처럼 확인한 범위를 밝힌다
  - 대상 신호와 시험 data의 상세 (옛 S16)는 backup B14로 옮겼다. 신호 목록은 S03 표와 B21
- slide 순서를 바꿔도 ID는 바꾸지 않는다 (proposal README 2절 4). 그래서 쪽 순서와 ID 순서가 다르다 (S15 Prior Work는 새 ID)
- **목차 slide와 "Thank you" slide는 두지 않는다** (10분판)
- **펀치라인은 S02 Our Answer와 S14 Conclusion의 key line에 같은 문장으로 둔다**
- **각 장은 앞 장이 남긴 물음에 답한다.** key line만 이어 읽어도 줄거리가 되어야 한다

## 2. 표지

- **제목은 "약어: 펀치라인" 형식이다.** 예: `PACT: One Answer per Page, from the Fewest Flash Reads`
- 제목 아래에 두 줄을 둔다:
  - 한 줄 부제: 무엇을 하는가 (`Re-running a MERMAID float's triggers over its flash log`)
  - 약어 풀이 줄: 글자마다 굵게, ` · `로 나눈다 (`**P**age-aligned starts · **A**nswers repeat · …`)
- 약어와 풀이는 `spec.py`의 `ACRONYM` · `EXPAND`에서 온다. 초안이므로 합의 뒤에 확정한다

## 3. 쪽의 틀

```
  topic (30 pt, 굵게, 가운데)           짧은 Title Case 주제. 약어를 써도 된다 ("PACT: The System")
  ===========================================================
  key line (22 pt, 남색, 굵게)          이 장의 주장 한 문장, 한 줄
  visual                                주장의 근거 (그림, 표, 다이어그램)
  evidence line (20 pt, 가운데)         숫자는 이 줄에만. 강조하지 않는다
  ===========================================================
  <n>  footer (20 pt, 회색)             약어 · 지표 정의 · 출처 한 줄          tag (지울 것)
```

- **key line은 한 줄이다.** 넘으면 문장을 줄인다 (생성기가 넓이를 검사한다)
- **숫자는 evidence 줄에 둔다.** 주장 문장이 숫자보다 먼저, 더 크게 보여야 한다. 숫자는 굵게 · 색 · 큰 글씨로 강조하지 않는다
- **footer:** 쪽 번호 오른쪽의 회색 한 줄이다. 그 장에서 처음 나온 약어, 생소한 지표, 출처를 적는다. 두 줄로 넘기지 않는다
- 회색은 footer, 쪽 번호, 작업용 표시에만 쓴다. 본문 글씨는 한 가지 진한 색 (#262626)이다
- 오른쪽 위 작은 회색 글씨는 본편 장의 시간만 쓴다 (`0:30`). 담당자 이름 (HJJ, LJH, Joint)은 쓰지 않는다 (12/10). backup · References에는 없다
- 표의 머리줄은 남색 바탕에 흰 굵은 글씨다. 모든 머리 칸에 이름을 붙인다
- **사진 · 남의 그림:**
  - 그림 아래에 작은 회색 출처 줄 (`Image: 저자, license`)을 둔다. 20 pt 규칙의 예외이며 NQE402와 같다
  - 모든 사진은 References에도 넣는다
  - 출처와 license는 `slides/final_v2/media/SOURCES.md`에 적는다. license가 불분명한 사진은 쓰지 않는다
- **문제 장 (S03)은 응용을 한눈에 보인다:** 왼쪽은 단순한 그림 (`make_illustration.py` → `media/float_scene.png`), 오른쪽은 서비스 표
  - 그림은 아이콘만 쓴다: 바다 속 float (직사각형), 해저 지진 (별 + 파면), 고래 (실루엣 + 소리), 위성 (몸체 + 격자 태양전지판 + 접시 안테나), float → 위성 점선 화살표 'event list'
  - float가 실제로 듣는 신호만 그린다 (hydrophone, 20 Hz 아래: 지진 P파 · T-phase, 참고래 · 대왕고래 call). 향유고래 click (수 kHz)은 대역 밖이다
  - 서비스 표 (Item / MERMAID float service): Signals (`Earthquakes, ocean sound, etc.`; 그림도 Ocean sound (수면 파도) 12/9; etc.를 누르면 B21 "What else does a float hear?"로 간다. 자세한 신호 목록은 B18에만 둔다), Users, Service (SLO 요약, 자세히는 S04), In use (지금도 쓰이는가), Data (공개 archive)
  - 'In use' 숫자는 1차 출처만 쓴다: EarthScope-Oceans OOS2025 초록 (약 100대 투입, 여럿이 6년 넘게 기록), EarthScope FDSN network MH (12/5 조회: float 19대 공개, 종료일 없음, 2025년 1대 추가)
- **References 장:** slide에 인용한 연구만, 묶음별 (Problem and field systems / Data / Prior work on stored records / Split recursions and warm-up / Pictures), 11 pt 두 단. 내용은 `spec.REFS`
- **모형화 backup (B16):** 무엇을 측정 · 에뮬레이션 · 모형화 · 추정했고 왜 그렇게 했는지 (논문 표 'What is measured')
- **데이터 출처를 밝힌다:** 논문 인용과 별도로, 데이터를 쓴 장의 footer에 `Data: …`를 적고 References에 '데이터 출처' 묶음을 둔다 (MH, FDSN 7D · XO · Z5 · X9 via EarthScope, USGS ComCat)

## 4. 시스템 부품 번호와 위치 안내

- **시스템 그림 (S05)은 부품에 번호를 붙인다:** ① Hydrophone, ② Flash log, ③ Datapath, ④ Firmware, ⑤ Satellite link, ⑥ Shore query (`spec.PARTS`)
- **한 부품을 다루는 장은 오른쪽 아래에 위치 안내를 둔다:**
  - 작은 시스템 지도 (float 테두리 안의 ①–④, 밖의 ⑤ · ⑥)
  - 해당 부품만 굵은 남색 테두리로 강조하고, 지도 위에 `③ Datapath`처럼 이름을 적는다
  - `spec.py`의 `loc`로 정하고, 생성기의 `locator()`가 그린다
- 같은 부품은 deck 전체에서 같은 번호와 이름으로 부른다. 제목에 번호를 붙여도 된다 (`③ Datapath on the Read Path`)

## 5. backup

- **제목은 `Backup N: 질문?` 형식이다.** key line은 질문에 대한 한 줄 답이다
- **B0 (질문 목록):**
  - 묶음별로 둔다: Method / Evidence / Cost / Parts
  - 질문을 누르면 그 backup으로 간다. 각 backup의 쪽 번호 `<Bn>`을 누르면 B0으로 돌아온다
  - 오른쪽 위의 `B27 Key numbers →`를 누르면 key numbers 쪽으로 간다
- **부품 backup (① … ⑥):**
  - 위: 왜 이 부품인가 (짧은 문장)
  - 왼쪽 아래: 표 `Alternative / Why not`
  - 오른쪽 아래: 위치 안내
- **Key numbers:**
  - 표 `What / Value / Slide`로 둔다. 쪽 번호 `<n>`을 누르면 그 본편 장으로 간다
  - 본편에 나온 숫자만 넣는다
- footer에는 그 backup의 출처를 적는다 (`Sources: …`)
- 링크는 생성기가 넣는다. PDF에서도 동작하는지 확인한다

## 6. 글

- 한 문장은 12단어 안팎이다. 주어와 동사로 시작하고, 능동태로 쓰고, 비유는 쓰지 않는다. 쉬운 낱말을 쓴다 (use, get, show, about, so, but)
- **전문 용어는 바꾸지 않는다:** flash page, recursive trigger, STA/LTA, warm-up, state slot, datapath, FPGA, bit-exact
- **발표에서 붙인 이름도 바꾸지 않는다:** Stage 1 (general, on the float), Stage 2 (detail, on shore), fixed start, continuous warm-up, restart at midnight, one answer per page, fewest reads, stitched answer, pressure channel
- 코드식 이름 (`GLs`, `d2_running`)과 실험 번호 (X149)는 slide에 쓰지 않는다
- **본문 (key line, 근거 줄, 문장, 표)에는 내부 표기를 쓰지 않는다** (HJJ 12/5): S1 · S2 · R 같은 service level 기호, ①–⑤를 문장 안에서 부르는 것 (목록 머리표로만 쓴다), 'stitched' · 'station-day' · 'host model' · 'read bound'. 쉬운 말로 쓴다 (예: 'answers joined after a lost message', 'days', 'PC model', 'a known read count'). 식의 기호 (q, L, s, ε)는 그 장 footer에서 정의한 뒤에만 쓴다. backup으로 가는 링크 글 ('Backup 17')은 예외다
- **유효숫자는 2–3자리다.** 숫자 범위는 `6~11`처럼 `~`로 쓴다. 모든 숫자에 단위를 붙인다
- **설계 그림은 우리 차이만 그린다 (HJJ 12/5):** 앞 page로 warm-up하고 뒤 page에서 검출하는 것은 선행연구 (S20 Belletti)에도 있으므로 S07에 그리지 않는다. S07은 page k → 시작 page c(k)의 고정 대응 (start step s마다 같은 시작)과, 두 조회가 page 8에 같은 시작 4를 쓴다는 것만 그린다
- **'fixed start'의 뜻을 오해 없게 쓴다 (HJJ 12/5):** 고정되는 것은 page k의 warm-up 시작 page c(k)이다. c(k)~k−1 page는 상태만 만들고 event를 내지 않으며, 요청한 page부터 그 상태로 event를 낸다. 조회의 시작이나 검출 시작이 고정되는 것이 아니다. 제목 · 단계 글은 'warm up from a fixed page'로 쓰고, 'fixed start'는 그림의 짧은 이름으로만 쓴다
- **그림마다 의도가 하나 있고, 모든 표시에 label을 단다 (HJJ 12/5):** 그림을 그리기 전에 '이 그림이 보여주는 한 가지'를 한 문장으로 정하고 (생성 함수 docstring의 'Intent:'), 그 문장이 그림 안이나 근거 줄에서 읽히게 한다. graph는 두 축 label과 점 · 선 · 막대가 무엇인지 (예: 'dot: one lookup · line: median') 그림 안에 적는다. 도식은 색 · 채움 · 괄호 · 점선마다 범례를 붙인다 (예: S07 'asked: reports events' / 'warm-up of page 8: state only'). 의도에 없는 장식과 표는 뺀다 (예: S08 slot 표 → 'saved states vs pages read' 막대, S09 위치 안내 대신 hardware 경계 점선)
- **줄바꿈은 의미 단위로 한다 (HJJ 12/5):** 두 줄 이상이 되는 글 (표 칸, 상자, 옆 글, References 항목)은 자동 줄바꿈에 맡기지 않고 spec 글에 `\n`으로 끊을 곳을 정한다 (구 · 절 경계, 예: 'Find 95 % of events,\n20 % of the link', '⑤\nSatellite link'). References는 '저자 · 학회지'와 '제목'을 두 줄로 나누고 긴 제목은 의미 경계에서 한 번 더 끊는다. 한 줄로 끝나야 하는 글 (key line, 근거 줄, footer)은 check_fit이 막는다. deck을 고칠 때마다 전 장을 그려 단어가 잘리거나 넘치는 줄이 없는지 본다
- **회색 글씨는 일부러 흐리게 할 때만 쓴다 (HJJ 12/5):** 이미 다룬 내용 (S18의 덮인 요구), footer, 쪽 번호, 작업 표시만 회색이다. 새로 보여주는 내용 (그림 label, 축 설명, 출처 이름, page 번호)은 진한 글씨로 쓴다
- **수식은 LaTeX로만 쓴다 (HJJ 12/5):** 식 (=, ≤ 등으로 기호를 잇는 것: c(k), L, s의 정의, 읽기 bound)은 slide 글자로 치지 않고 xelatex image로 넣는다 (`make_hjj_figs.tex_png`, spec의 `eq=` / 그림). 본문 · 표 · key number에는 식 대신 말로 쓴다 (예: 'at most', 'at least', 'pages asked, one warm-up, one step'). 설정값 표시 (q = 64, L = 3, k = 4)와 기호 하나 (ε, m)는 글자로 써도 된다. 첨자는 제 모양 (Tₛ)
- 식은 한 장에 하나다. 그 장 안 (footer 포함)에서 모든 기호를 정의한다. 유도는 올리지 않는다

## 7. 숫자와 검사

- 모든 숫자는 `results/*.md`나 논문에서 가져온다. `spec.py`의 `src`에 파일을 적고, 그리기 전에 원본에서 다시 확인한다
- `(verify)`가 붙은 숫자는 확인 전에는 최종 deck에 넣지 않는다. `(pending)`은 결과가 나오면 채운다
- **장마다 점검:**
  - key line이 한 줄인가
  - 가장 눈에 띄는 것이 key line인가
  - footer가 한 줄이고, 처음 나온 약어를 정의하는가
  - 부품 장에 위치 안내가 있는가
- **deck 전체 점검:**
  - 펀치라인이 S02와 S14에 같은 문장으로 있는가
  - 링크가 PowerPoint와 PDF에서 모두 맞는 쪽으로 가는가
  - 마지막에 모든 쪽을 그림으로 열어 겹침 · 넘침 · 정렬을 눈으로 확인한다

## 대본 (12/5)

- `script/`: 정진 구간은 전체 대본 (`HJJ_script.md`), 지환님 구간은 꼭 들어갈 내용과 넘김 문장만 정한 spec (`LJH_script_spec.md`), 공통 규칙과 PACT 약자 표는 `script/README.md`
- PACT 약자는 S01에서 네 글자의 뜻을 한 구씩 말하고, 정진 구간 S02에서 P · C · T를 S07 · S08 · S09와 잇고, 지환님 구간 S10 (T), S12 (A), S14 (전체)에서 회수한다
