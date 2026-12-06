# HJJ script (S19 → S21, 3:20)

12/6 발표 공지 (팀당 8분, 넘긴 내용은 평가 안 함, `../NOTICE_1216.md`)에 맞춰 4:05 → **3:20**으로 줄였다. 본편 전체는 7:30이다.

장마다 다음을 적었다:
- [시간 · 대략 단어 수]
- **화면 단서**: 말하기 전에 볼 화면 글자 (암기의 출발점)
- 대본: 굵은 글씨는 강조해서 말할 곳, `→`는 그림에서 가리킬 곳이다
- **다리**: 마지막 문장이 다음 장의 첫 문장을 부른다. 마지막 문장만 기억하면 다음 장이 따라온다

원칙:
- 문장을 짧게 끊고, 한 문장에 한 생각만 둔다
- 발음이 어려운 단어를 쉬운 말로 바꿨다. 다른 논문은 이름 대신 "the first one / the second one"으로 가리킨다
- 숫자는 화면에 보이는 값만 읽는다. 읽는 법은 아래 발음 메모에 있다
- 원어민식 연결어 ("Here's", "So", "But")를 넣었다
- 속도는 분당 약 130단어다. 천천히 말해도 시간 안에 든다

---

## 한눈에: 장마다 한 단어 고리

```
 S19 remembers -> S20 two ways -> S06 we tested -> S02 PACT -> S07 P -> S08 C -> S09 T -> S21 slots -> (video) Jeehwan
     (기억)        (두 방법)       (시험)            (답)        (시작)   (최소)   (회로)   (slot)       (영상)
```

| 장 | 첫 문장 | 마지막 문장 = 다리 |
|---|---|---|
| S19 | Thanks, Jeehwan. First, quick background. | So **where it starts** matters. |
| S20 | People have fixed this in **two ways**. | So **which page** should each query warm up from? |
| S06 | We tested what happens if each request picks its own start. | ... a hundred and twenty-four times **more pages**. |
| S02 | So two needs are still open. | Next: **P, C, and T**. |
| S07 | **P**: page-aligned starts. | ... so it gets **the same events**. |
| S08 | **C**: certified fewest reads. | More states just add **logic**. |
| S09 | **T**: triggers in hardware. | ... a hundred forty-two microseconds on the board. |
| S21 | Each run keeps its own **slot**. | Jeehwan will now show it **running on the board**. |

---

## S19 · Background: Where a Trigger Starts [0:25 · ~55]

**화면 단서:** key "A recursive trigger remembers the past, so where it starts matters." · 위 식의 파란 항 · 아래 파란 선 / 빨간 원

> **Thanks, Jeehwan.** First, quick background.
> A float runs a **recursive** trigger. Each new average is built from the old one, the blue part. So it **remembers the past**.
> `→ blue line` Here's a real pressure record with a small quake. Warmed up, the trigger fires right on it.
> `→ red circle` Started cold, it fires **too early**, on nothing.
> So **where it starts** matters.

## S20 · Background: Two Prior Fixes [0:25 · ~55]

**화면 단서:** key "Prior fixes split one long run; a float's queries don't line up with it." · 세 줄 (점선 괄호, 화살표, 빨간 짧은 막대)

> People have fixed this in **two ways**.
> `→ first row` **The first one** cuts a long run into blocks. Each block warms up on the pages before it.
> `→ second row` **The second one** passes the state from block to block.
> Both assume **one long run, cut once**.
> `→ red bars` But a float gets **short queries** that start anywhere and overlap.
> So **which page** should each query warm up from?

## S06 · Observation: The Start Matters [0:30 · ~65]

**화면 단서:** key "Observed: the start changes answers, and restarting costs reads." · ④ 줄, ⑤ 줄 · ev "7.9 % … 124×"

> We tested what happens if each request **picks its own start**.
> `→ two request bars` Two requests ask for page eight, but start at different pages. So request B **misses an event** that A finds.
> On twenty pressure channels, after a lost message, the re-asked lists differed on **thirty-three days out of four hundred twenty**.
> `→ midnight bar` Restarting at midnight fixes that. But it reads **a hundred and twenty-four times** more pages.

## S02 · Our Answer [0:25 · ~50]

**화면 단서:** key "Fix where each page's warm-up starts: one answer per page, fewest reads." · 왼쪽 세 칸 (위 → 아래)

> So two needs are still open: **one answer per page**, and **the fewest reads**.
> Our answer is **PACT**: warm up each page from a **fixed page**.
> `→ left boxes, top to bottom` Then every query gets one answer per page, from the fewest reads. We prove it, and hardware runs it.
> Next: **P, C, and T**.

## S07 · Warm Up from a Fixed Page [0:25 · ~55]

**화면 단서:** key "Each page k warms up from a fixed page c(k), the same in every query." · 아래 page 줄 · query 막대 두 개

> **P: page-aligned starts.** Each page warms up from a fixed page: go back *L* pages, then round down to a step of *s*.
> `→ bottom row` Here, pages eight and nine **both start at page four**.
> `→ query bars` Query one asks for six to nine, query two for eight to thirteen. Both start page eight at page four, so it gets **the same events**.

## S08 · Fewest Reads [0:25 · ~50]

**화면 단서:** key "A query reads its pages, one warm-up and one start step; none reads fewer." · 왼쪽 막대 (세 색) · 오른쪽 막대 그래프 (m = 1, 2, 3)

> **C: certified fewest reads.**
> `→ bar` A query reads its own pages, one warm-up, and at most one step. We prove that nothing reads fewer **without stored state**.
> `→ chart` With one saved state, every page warms up again: **two hundred fifty-six** reads. With two, **sixty-nine**. More states just add **logic**.

## S09 · ③ Datapath on the Read Path [0:25 · ~50]

**화면 단서:** key "A datapath beside the flash runs the trigger; firmware sets each start." · 점선 상자 · firmware 상자 · 오른쪽 표 (142 µs)

> **T: triggers in hardware.**
> `→ dashed box` Pages go from flash **straight into a datapath** next to it: the buffer, the averages, the filter, and the saved states. They skip the processor.
> `→ firmware box` Firmware only sets where each page **starts**.
> `→ table` One page read takes **a hundred forty-two microseconds** on the board.

## S21 · ③ Datapath: Slots Keep the Runs [0:20 · ~40]

**화면 단서:** key "Each slot keeps one run across pages; firmware loads it only when a run starts." · 빨간 ▼ 표시 · 오른쪽 표

> Each run keeps its own **slot**.
> `→ red marks` Firmware loads a slot **only when a run starts**. Otherwise, the keep bit holds it.
> `→ table` **Three slots** are enough, for **seven percent** more cycles per page.
> Jeehwan will now show it **running on the board**.

---

## 시간이 밀릴 때 (실전용)

시각은 모두 **발표 시작 (표지)부터** 잰다. 지환님 앞 구간은 2:05에 끝난다.
- S06이 끝났을 때 계획은 **3:25**다. **3:35를 넘었으면** S02는 첫 두 문장만 말하고 "Next: P, C, and T"로 넘긴다
- S09가 끝났을 때 계획은 **5:05**다. **5:15를 넘었으면** S21은 첫 문장과 마지막 문장만 말한다
- 정진 구간이 끝나는 목표는 **5:25**다 (앞 구간 2:05 + 정진 3:20)

---

## 발음 메모

**숫자 읽는 법 (화면 값 그대로)**

| 화면 | 읽기 |
|---|---|
| 33 of 420 | thirty-three days out of four hundred twenty |
| 124× | a hundred and twenty-four times |
| 256 / 69 | two hundred fifty-six / sixty-nine |
| 142 µs | a hundred forty-two microseconds |
| 7 % | seven percent |

**강세 (굵은 부분을 세게)**
- re-**CUR**-sive
- **DAY**-ta-path
- **MY**-cro-sec-onds
- **FIRM**-ware

**논문 이름은 말하지 않는다**
- S20에서 선행 논문은 "the first one", "the second one"으로 가리킨다. 저자와 연도는 화면 캡션에 있다
- 질문에서 이름을 물으면 "It's on the slide" 하고 캡션을 가리키거나, Backup 21로 넘긴다

**바꾼 단어 (전 → 후)**

| 전 | 후 | 이유 |
|---|---|---|
| statistics | the averages | 자음이 몰려 발음이 어렵다 |
| a multiple of the start step | round down to a step of s | multiple은 발음과 뜻 전달이 어렵다 |
| re-warms | warms up again | re-warms는 낯선 말이다 |
| Belletti / Nehab | the first one / the second one | 이름을 잘못 읽는 실수를 없앤다 |
| carries its past | remembers the past | 화면 key 줄과 같은 말로 맞췄다 |
| a false event | fires too early, on nothing | 그림 없이도 알아듣는다 |

**8분에 맞추며 뺀 것 (질문이 오면 backup으로)**

| 뺀 내용 | 어디서 답하나 |
|---|---|
| M3.1, 09:00 같은 S19 그림 세부 | 화면 foot에 있음 |
| S06의 7.9 % 읽기 (33 / 420만 읽음) | 화면 ev에 있음 |
| S02의 board 숫자 (460, 6~11 page) | 지환님 S10이 말함 |
| S07의 L = 4, s = 2와 L을 정하는 식 | 화면 foot와 식, B4 (ε) |
| S08의 q, L, s 글자 설명 | 화면 foot |
| S09의 50 MHz, Artix-7 | 화면 표 |
| S21의 slot 재사용 설명, 2~4× | 화면 ev, foot |

---

## Q&A에서 자주 나올 질문 (backup 연결)

- "Why not start each page from itself?" → B1
- "Why not a longer continuous warm-up?" → B2
- "How is ε chosen?" → B4
- "How do you differ from prior split recursions?" → B21 (S20 footer 링크)
- "What did you measure and what did you model?" → B20
