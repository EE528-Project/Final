# Final 발표 v2 spec (12/16, 10분, 영어) — 2026-12-05

- **이 문서의 역할:** slide별 spec (1–3절)과, 이미 있는 규칙 문서에 없는 나머지 형식 규칙 (4–7절)을 둔다
- **이미 있는 규칙은 여기서 반복하지 않는다.** 아래 문서를 그대로 따른다:
  - `slides/proposal/README.md` 1–3절: CAMEL template, 맑은 고딕 20 pt 이상, slide 하나 = 메시지 하나, 작업 규칙 (pptx는 한 번에 한 사람, 카톡 알림, `[slides]` commit), 담당 표시 shape, 제출 전 확인
  - `slides/final/FIGURE_STYLE.md`: 그래프 (Origin 형식), 다이어그램 (Visio 형식), template 격자 · 균형 · 글씨 색, 자동 검사
  - `slides/final/TERMS.md`: 공개 용어 (slide에는 이 용어만 쓴다)
- **이야기의 근거와 숫자:**
  - 논문 `paper/journal/main_iotj.tex`, 논증 `paper/journal/ARGUMENT.md`, 결과 `results/*.md`
  - 범위는 MERMAID float가 재는 신호다 (ARGUMENT 83). 다른 신호의 결과는 backup에도 넣지 않고, 질문이 오면 말로만 답한다
- **자리표시 deck:**
  - `python3 slides/final_v2/make_placeholders.py` → `final_v2_placeholders.pptx`, `.pdf`
  - 내용은 `spec.py` 하나에서 온다 (이 문서의 1–3절과 같은 내용)

## 1. 펀치라인과 흐름

- **펀치라인:** "Start each page's warm-up at a fixed function of the page number: every page gets one answer in every query, from the fewest flash reads."
- **세 부분 (Outline 구분 = 정리 slide의 세 줄):**
  - A. A float keeps what it cannot send
  - B. Fix where each page's warm-up starts
  - C. Put it on the read path

```
 S01 Title
 A: S02 Problem -> S03 Link -> [S04 Outline] -> S05 System -> S06 Why hard -> S07 Requirement
 B: [S08 Outline] -> S09 Fixed start -> S10 Fewest reads
 C: [S11 Outline] -> S12 Datapath -> S13 Board -> S14 Accuracy -> S15 Consistency
    S16 Limits -> S17 Summary
 B0 Backup list -> B1 .. B9 -> R References
```

## 2. slide별 spec

| ID | 제목 | key line (초안) | 그림 · 근거 | 숫자 출처 | 상태 |
|---|---|---|---|---|---|
| S01 | Title | (표지) 두 줄: "Re-running a float's triggers over its flash log" / "One answer per page, from the fewest reads" | — | — | 초안 |
| S02 | The Problem | A drifting float sent 10 of the 213 earthquakes it had recorded: a trigger fixed before deployment decided what reached shore. | float → buffer → trigger → satellite, 213 vs 10 | pipat2022 (논문 Intro) | 초안 |
| S03 | The Link | The satellite link carries a few hundred bytes a day: an event list fits, the raw record does not. | 답 크기 vs 하루 몫 표 (tab:sizes) | 논문 Table "Answer sizes" | 초안 |
| S04 | Outline (A) | — | A 검은색, B · C 회색 | — | 초안 |
| S05 | The System | Keep the raw record in flash; the shore sends an interval and a trigger configuration, and the node returns only the event list. | fig_system | 논문 Fig. 1 | 초안 |
| S06 | Why It Is Hard | A recursive trigger carries state from every past sample, so where a page's run starts changes its answer. | 같은 page를 시작점이 다른 두 질의로: 답이 다름 (새 그림) | 새 그림 (지표 · 구성 확인 뒤 그림) | 초안 |
| S07 | What a Float Needs | Answers arrive in pieces over several surfacings, so each page must give one answer in every query. | 잃은 message → 그 page만 다시 묻기 → 합치기; 연속 warm-up 7.9 % station-day 불일치 vs 고정 시작 0 | X149 | 초안 |
| S08 | Outline (B) | — | B 검은색 | — | 초안 |
| S09 | Fix the Start | Start each page's warm-up at a fixed function of the page number. | fig_schedule (c(k), 두 질의가 같은 시작점) | 논문 Fig. schedule | 초안 |
| S10 | Fewest Reads | With m state slots a q-page query reads q + L + ⌈L/(m−1)⌉ pages, and no recomputation without stored state reads fewer. | 식 (xelatex 이미지) + slot당 LUT/FF 표 (m = 1–4) | 명제 opt, X85 | 초안 |
| S11 | Outline (C) | — | C 검은색 | — | 초안 |
| S12 | The Datapath | A read-path datapath runs the schedule beside the flash, with the firmware only stepping the start pages. | fig_datapath | 논문 Fig. datapath, X85 (Artix-7 50 MHz) | 초안 |
| S13 | On the Board | On pressure-channel earthquake lookups, all 460 board requests matched the host model bit for bit, within the read bound. | 요청 수 · bit-exact · 읽기 중앙값 6–11 page · 자정 재시작 대비 1/124 | X150 | 초안 |
| S14 | Same Events as Streaming | On the float's kind of signal, the fixed start gives the streaming trigger's events. | 압력 channel 20 station J (deployment별) | X151 (a) (대기), X148 | 결과 대기 |
| S15 | One Answer per Page | Stitched answers equal one-shot answers with the fixed start; a continuous warm-up differs on 7.9 % of station-days. | 막대 2개 (고정 시작 0 %, 연속 7.9 %) + pick 27/27 같음 | X149 | 초안 |
| S16 | Limits | On a float, reads cost about 2 % of the energy budget, and the recall gain comes from keeping the record. | 한계 세 줄 (그림: 예산 막대) | 논문 Cost 절, X141 | 초안 |
| S17 | Summary | (세 줄 = A · B · C) + 펀치라인 | — | — | 초안 |
| B0 | Backup | 질문 목록 (두 열) | — | — | 초안 |
| B1 | How much energy does a lookup cost? | 비용 | 논문 Cost 절, X150 | | 초안 |
| B2 | What about the vertical seismometers? | 20 station 수직 지진계 결과 (대리 sensor) | X135 | | 초안 |
| B3 | How is ε chosen? Is 0.99 significant? | ε 규칙과 bootstrap 구간 | X144, X145 | | 초안 |
| B4 | Why not start each page from itself? | page-local 시작의 손실 | X148 R2w, Lemma | | 초안 |
| B5 | Why not a longer continuous warm-up? | 겹치는 요청의 답이 갈림 | X149, X142 | | 초안 |
| B6 | Why not store every configuration's state? | 격자 checkpoint 비용 | X143 | | 초안 |
| B7 | Does re-running raise recall? | 기록 보관이 recall을 올린다 | X132, X141 | | 초안 |
| B8 | How does this differ from prior work? | pane, overlap-save, PRESTO 비교 | 논문 Related Work | | 초안 |
| B9 | Were the tests chosen after the fact? | 등록 ledger (규칙 commit 시각) | supplement ledger | | 초안 |
| R | References | | | | 초안 |

## 3. 담당과 시간 (초안)

- 담당: HJJ가 초안을 모두 만든다. 지환님은 S12 (datapath)와 S10 (slot 비용)을 검토한다 (12/6 PhD 마감 이후)
- 시간: 본문 9:30 이하 (10분 발표). slide별 시간은 담당 표시에 적는다

## 4. 쪽 배치 (위에서 아래로 한 방향)

```
  제목              짧은 주제 (key line을 반복하지 않는다)
  key line          이 slide의 결론 한 줄 (template의 key line 자리)
  그림              결론의 근거. 그림 안에서도 위 -> 아래, 왼쪽 -> 오른쪽
  설명 줄           그림이 말하는 숫자 · 사실 하나
  -----------
  각주              생소한 말 · 지표 풀이 한 줄
```

- 표지에는 제목 두 줄만 둔다. 설명은 말로 한다
- 작업용 표시 (`S05 · HJJ · 0:40`)는 오른쪽 아래에 두고 제출 전에 지운다. backup 쪽 번호는 `<B1>`처럼 쓴다
- 같은 종류의 slide는 제목 위치와 크기가 같다

## 5. 그림 · 표 · 색 (FIGURE_STYLE.md에 없는 것)

- 모든 slide에 그림이나 다이어그램을 둔다. 장식이 아니라 동작 · 구조 (연결, 흐름, 비교)를 보여 준다
- 아이콘은 같은 뜻에 같은 그림을 쓴다 (float, flash, satellite, shore, datapath). 선 아이콘을 쓰고 출처를 References에 적는다
- 같은 구조를 비교할 때는 같은 그림을 쓰고 바뀌는 부분만 강조한다 (예: 두 질의의 시작점)
- **표:**
  - PowerPoint의 진짜 표를 쓴다. 가로줄만 두고 (맨 위 · 머리줄 아래 · 맨 아래는 진하게, 행 사이는 옅게), 세로줄과 칸 색은 없다
  - 표마다 볼 곳을 표시한다: 요점 줄 · 열은 굵게, 핵심 값 하나 (많아야 둘)만 강조색
  - key line이 말하는 숫자가 표에 실제로 있는지 확인한다
- **각주:** 표나 그래프의 생소한 지표는 아래 각주에 한 줄로 정의한다 (예: "J: matched events / all events of either trigger")
- **이름:**
  - 코드식 이름 (`d2_running`, `GLs`)과 내부 실험 번호 (X149)는 slide에 쓰지 않는다. 출처는 backup 번호 (B5)로 쓴다
  - 같은 대상은 한 가지로 부른다 (float, pressure channel, fixed start, continuous warm-up)
- 예시 그림은 화면에 그렇다고 밝힌다 ("illustration")

## 6. 애니메이션 대신 빌드 slide (PDF 발표)

- 같은 배치의 slide를 상태마다 한 장씩 만든다 (최대 3장). 제목 · key line · 쪽 번호는 그대로 두고 새 부분만 더한다. 쪽 번호는 같게, 작업용 표시는 S06a / b / c로 쓴다
- 설명 줄은 마지막 상태에만 둔다. 마지막 상태만 봐도 완전해야 한다
- **Outline 구분 slide:** 부분이 바뀔 때마다 둔다. 지금 부분은 검은색, 나머지는 회색 (template 방식)
- **backup:**
  - 질문 하나 = 한 장. 제목 = 질문, key line = 한 줄 답, 그림 = 근거
  - B0 목록은 두 열로 둔다. 목록의 질문을 누르면 그 쪽으로 가고, backup 쪽 번호를 누르면 목록으로 돌아온다 (PDF 링크)

## 7. 숫자와 검사

- 모든 숫자는 `results/*.md`나 논문에서 가져오고, `spec.py`의 출처 칸에 파일을 적는다. 그리기 전에 원본에서 다시 확인한다
- 서로 다른 실험의 숫자를 본문 한 slide에 섞지 않는다
- **검사 (PDF에서 한다):**
  - 한 줄로 쓴 문단이 두 줄로 갈라지지 않는다 (단어가 끊기거나 마지막 글자가 혼자 남지 않는다)
  - 내용이 칸 높이의 72–90 %를 차지하고, 위아래 여백 차이가 0.35 in 이하다
  - 각주는 한 줄이고, 링크는 맞는 쪽을 가리킨다
- 마지막에는 사람이 눈으로 본다: 모든 slide를 그림으로 열어 겹침 · 넘침 · 정렬을 확인한다
