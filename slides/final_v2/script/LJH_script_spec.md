# LJH script spec (지환님 구간)

지환님 대본은 지환님 말투로 자유롭게 쓰시되, 아래 **꼭 들어갈 내용 (Must)** 과 **넘김 문장 (Handoff)** 만 지켜 주세요. 나머지 표현, 순서, 예시는 자유입니다. 숫자는 slide에 있는 것만 씁니다 (`README.md` 공통 규칙).

구간: S01 표지 (0:15) → S03 → S05 → S04 → S18 (2:05까지) → [정진 S19 ~ S21, 3:30, 5:35까지] → S10 → S11 → S12 → S13 → S14 + demo 영상 (2:10, **7:45에 끝**)

**12/6 변경 (발표 공지: 팀당 8분, 8분을 넘긴 내용은 평가하지 않음, `../NOTICE_1216.md`):**
- 본편 9:40 → 7:45 (12/8: 8분 안이면 되므로 7:30에서 7:45로; 15초는 YouTube 여는 시간 · 말 끊김 여유)
- S15 (Prior Work: Two Stages in the Field)는 backup **B22**로 옮겼다. 질문이 오면 B22로 간다
- 장마다 시간을 줄였다. 아래 [시간]이 새 값이다
- **FPGA demo 영상은 발표 맨 끝 (12/8):** S14 (결론) 아래의 링크 '▶ Demo: the board running'을 눌러 YouTube 영상 (14초, 2배속)을 틀고 그것으로 끝낸다. S10에는 영상의 마지막 장면을 정지 그림으로 둔다. `../VIDEO_PLAN.md`
- **안전장치:** S13이 시작될 때 (계획 6:50) 7:05를 넘었으면 S13은 key 한 줄만 말하고 S14로 간다. S14 (결론)는 반드시 8:00 전에 끝낸다. **S14 시작 (계획 7:10)이 7:25를 넘었으면 demo 영상은 건너뛰고** 결론만 말하고 끝낸다

---


- **12/8 추가:** S10 · S12 왼쪽 위에 **P A C T** 칸이 있고 지금 글자가 칠해져 있다 (S10은 T, S12는 A). 그 장을 "T, triggers in hardware, on the board" / "A is for answers repeat"처럼 시작하면 정진 구간 (P, C, T)과 이어진다
- **12/6 추가:** 모든 본편 장의 오른쪽 아래에 다음 장을 알려 주는 회색 'Next: …'가 있다 (넘기는 말을 외우지 않아도 된다). 담당 표시 (S03 · LJH · 0:30)는 오른쪽 위 구석으로 옮겼다
## S01 · Title [0:15]

- **Must:** 제목 'PACT: One Answer per Page, from the Fewest Flash Reads', 팀과 두 발표자
- **Must (PACT 약자, 각 글자의 뜻을 한 구씩):**
  - **P**age-aligned starts: each page warms up from a page fixed by its number
  - **A**nswers repeat: the same page gives the same events in every query
  - **C**ertified fewest reads: we prove how few flash pages a query must read
  - **T**riggers in hardware: a datapath beside the flash runs the trigger
- 자유: 인사, 어떤 순서로 말할지 한 줄

## S03 · A Float Keeps What It Cannot Send [0:30]

- **Must:** float이 기록한 지진 213개 중 10개만 보냈고 나머지는 flash에 남았다 (key line)
- **Must:** 위성 link는 떠오를 때마다 수백 byte만 보낸다 → event 목록은 들어가고 원자료는 안 들어간다
- 자유 (12/6, 시간이 남을 때만): service 목표 두 개 'find 95 % of events' and '20 % of the link' (S04에서 다시 나온다)
- **Must:** 실제로 쓰이는 서비스라는 것: about 100 floats since 2018, 공개 data (FDSN network MH)
- 자유: 그림 설명 (지진과 고래 소리를 듣고 위성으로 event 목록을 보냄), 'etc.' 신호는 B18에 있다는 말

## S05 · PACT: The System in Two Stages [0:30]

- **Must:** stage 1은 float 위의 범용 trigger, stage 2는 육상에서 세부 분석 (분류, float 간 짝 맞추기)
- **Must:** 부품 번호 ①~⑥을 한 번 짚는다. 이후 장 오른쪽 아래 작은 그림이 이 번호를 쓴다
- **Must:** 'One query: an interval and a trigger setting. One answer: the event list.'
- 자유: 각 부품 설명의 깊이

## S04 · What a Re-run Must Do [0:25]

- **Must:** 다시 돌리기 (re-run)가 해야 할 다섯 가지를 번호로: ① 새 설정으로 다시 돌리기 ② link에 맞추기 ③ streaming과 같은 event ④ page마다 답 하나 ⑤ 가장 적은 읽기
- **Must:** 에너지는 제약이 아니다: 하루 전체를 훑어도 하루 예산 74 J의 약 2 % 이하
- 자유: 'Where:' 부품 이름을 다 읽을지 (작은 그림으로 충분하면 생략 가능)

## S18 · What Prior Work Covers [0:25]

- **Must:** ①~③은 선행연구가 덮는다 (각 줄 아래 작은 글씨의 연구 이름 정도만)
- **Must:** ④ page마다 답 하나, ⑤ 가장 적은 읽기는 남아 있다. 재귀 trigger는 page를 넘어 상태를 가지고, 나눠 돌리는 재귀는 서버에서 돈다
- **Handoff (끝 문장, 그대로):** "So two needs are still open. Jeongjin will show why, starting from how a recursive trigger works."

## S10 · Board: Bit for Bit [0:25]

- **Must:** 정진의 끝 문장 "Now, Jeehwan will show our board results."를 받아 시작 (12/9 바뀜)
- **Must (정지 그림, 12/8):** 왼쪽 그림 (영상 마지막 장면)을 가리키며 말한다. 끝에 "We'll show it running at the end." 한 줄. 참고로 그림 내용: 영상은 노트북 터미널 + board 화면이고, 순서는 lookup 요청 → board 답 (event 수, 시간) → PC model → 'BIT-EXACT YES', 'SAME ANSWER on shared pages YES'다 (Gorda GB220 해저 압력, M3.4, X150 lookup 하나). 말 예시: "The laptop sends a lookup to the board, and the board sends back its events. They match the PC model bit for bit, and two overlapping requests agree on the shared page. We'll show it running at the end."
- **Must:** 해저 압력 data에서 board 요청 460개가 모두 PC model과 bit-exact; 읽은 page는 중앙값 6~11, S08의 bound 안
- **Must (T 회수):** 'T, triggers in hardware'가 실제 board에서 같은 답을 낸다는 것

## S11 · Same Events as Streaming [0:25]

- **Must:** ε 0.005 (채택)에서 일치도 J 중앙값 0.9992~1.0000, 해저 압력 네 배치와 계류 hydrophone 두 곳 (NRS02, NRS04, 84일) 모두
- **Must:** 원거리 지진 P파: 해저 압력 382개에서 같은 sample pick 99.8 %, hydrophone 62개에서 100 % (1,498개 모두)
- **Must:** 판정 규칙을 실행 전에 정했고 판정한 것은 모두 충족 (첫 21일 hydrophone은 P파가 9개뿐이라 pick 판정 안 함)
- **Must:** 그래프 읽는 법 한 마디: 점은 설정들의 중앙값, 막대는 가장 낮은 값까지; 파랑 ε 0.005, 회색 ε 0.05; 오른쪽 칸이 float와 같은 물속 hydrophone

## S12 · One Answer per Page [0:25]

- **Must (A 회수):** 'A, answers repeat': 잃은 message 뒤 다시 물어 합친 목록이 request의 시작부터 warm-up하면 420일 중 33일 다르고, 고정 시작은 0일
- 자유: 왜 이것이 float에서 중요한지 (접촉이 끊기고 다시 묻는 일이 잦음)

## S13 · What It Buys a Float [0:20]

- **Must:** 조회마다 읽을 page 수가 실행 전에 정해진다 (S08의 bound; 조회 하나는 중앙값 6~11 page) (key line)
- **Must:** 하루 전체를 훑어도 하루 에너지 74 J의 약 2 % 이하: 작은 예산 안에서 읽기와 시간이 미리 정해진다
- **Must:** float에 query 상태가 남지 않는다: 잃은 message는 그 page만 다시 묻는다 (S12)
- 피할 말: 'not energy'처럼 부정형으로 끝내지 않는다 (긍정형: 예산 안에서 미리 정해진 읽기)

## S14 · Conclusion + demo [0:35]

- **Must:** 펀치라인 그대로: "Start each page's warm-up at a fixed page: one answer per page, from the fewest reads."
- **Must:** PACT 네 글자를 한 번 더 (P · A · C · T가 각각 S07, S12, S08, S09 · S21 · S10에서 보였다는 정도)
- **Must (demo, 12/8):** 결론을 말한 뒤 "Here it is running on the board." 하고 아래 링크를 눌러 YouTube 영상 (14초)을 튼다. 영상 위에 짧게 말한다 (예: "A lookup goes to the board … the events come back … bit-exact, and the same answer on the shared page."). 영상이 끝나면 "Thank you."로 끝낸다
- 발표는 조교님 컴퓨터에서 PDF로 한다 (인터넷 됨, 로컬 mp4는 못 씀). 링크가 안 열리면 S10 그림을 가리키며 한 줄로 말하고 끝낸다
- 자유: 남은 일 한 줄

---

## 피할 말

- 'first', 'novel', 'new here'
- 내부 표기: S1 / S2 / R, 실험 번호 (X150 등), 'stitched', 'station-day', 'host model', 'read bound'
- 'fixed start'를 '조회 시작이 고정된다'로 설명하는 것 (`README.md` 참고)
