# HJJ script (S19 → S21, 4:05)

장마다 다음을 적었다:
- [시간 · 대략 단어 수]
- **화면 단서**: 말하기 전에 볼 화면 글자 (암기의 출발점)
- 대본: 굵은 글씨는 강조해서 말할 곳, `→`는 그림에서 가리킬 곳이다
- **다리**: 마지막 문장이 다음 장의 첫 문장을 부른다. 마지막 문장만 기억하면 다음 장이 따라온다

12/6 고친 원칙:
- 문장을 짧게 끊고, 한 문장에 한 생각만 둔다
- 발음이 어려운 단어 (statistics, multiple, re-warms, certified 단독 등)를 쉬운 말로 바꿨다
- 숫자는 화면에 보이는 값만 읽고, 읽는 법을 영어로 적었다
- 원어민식 연결어 ("Here's", "So", "But", "That's")를 넣었다

---

## 한눈에: 장마다 한 단어 고리

```
 S19 remembers -> S20 two fixes -> S06 we tested -> S02 PACT -> S07 P -> S08 C -> S09 T -> S21 slots -> Jeehwan
     (기억)         (두 해법)        (시험)            (답)        (시작)   (최소)   (회로)   (slot)
```

| 장 | 첫 문장 (화면 key 줄과 같은 생각) | 마지막 문장 = 다리 |
|---|---|---|
| S19 | A float runs a recursive trigger. | So **where it starts** matters. |
| S20 | People have fixed this before, in two ways. | So **which page** should each query warm up from? |
| S06 | We tested what happens if each request picks its own start. | ... a hundred and twenty-four times **more pages**. |
| S02 | So two needs are still open. | Next: **P, C, and T**. |
| S07 | **P**: page-aligned starts. | ... the slowest time constant and the allowed error. |
| S08 | **C**: certified fewest reads. | More states just add **logic**. |
| S09 | **T**: triggers in hardware. | ... including page open and firmware. |
| S21 | Each run keeps its own **slot**. | Now **Jeehwan** will show you the results. |

---

## S19 · Background: Where a Trigger Starts [0:30 · ~65]

**화면 단서:** key "A recursive trigger remembers the past, so where it starts matters." · 위 식의 파란 항 · 아래 파란 선 / 빨간 원

> **Thanks, Jeehwan.** First, some quick background.
> A float runs a **recursive** trigger. Look at the formula. Each new average is built from the old one, the blue part. So the trigger **remembers the past**.
> `→ blue line` Here's a real pressure record with a small earthquake, magnitude three. Warmed up from nine a.m., it fires once, right on the quake.
> `→ red circle` Started cold, it fires **too early**, on nothing.
> So **where it starts** matters.

## S20 · Background: Two Prior Fixes [0:35 · ~75]

**화면 단서:** key "Prior fixes split one long run; a float's queries don't line up with it." · 세 줄 (점선 괄호, 화살표, 빨간 짧은 막대)

> People have fixed this before, in **two ways**.
> `→ first row` **The first one** cuts one long run into blocks. Each block **warms up** on the pages before it. That's the dashed bracket.
> `→ second row` **The second one** passes the state from one block to the next. That's the arrow. It's exact, but it needs every block before it.
> Both assume **one long run, cut once**.
> `→ red bars` But a float gets **short queries**. They start anywhere, and they overlap.
> So **which page** should each query warm up from?

## S06 · Observation: The Start Matters [0:35 · ~75]

**화면 단서:** key "Observed: the start changes answers, and restarting costs reads." · ④ 줄, ⑤ 줄 · ev "7.9 % … 124×"

> We tested what happens if each request **picks its own start**.
> `→ two request bars` Two requests ask for page eight. They start warming up at different pages. So request B **misses an event** that A finds.
> On twenty pressure channels, we cut each day after a lost message, asked again, and joined the lists. They differed on **thirty-three days out of four hundred twenty**. That's about eight percent.
> `→ midnight bar` Restarting at midnight fixes that. But it reads **a hundred and twenty-four times** more pages.

## S02 · Our Answer [0:30 · ~70]

**화면 단서:** key "Fix where each page's warm-up starts: one answer per page, fewest reads." · 왼쪽 세 칸 (위 → 아래) · 오른쪽 그래프

> So two needs are still open: **four**, one answer per page, and **five**, the fewest reads.
> Our answer is **PACT**: warm up each page from a **fixed page**.
> `→ left boxes, top to bottom` Then every query gets one answer per page, from the fewest reads. We prove it, and hardware runs it.
> `→ chart` On the board, all **four hundred sixty** requests matched, bit for bit, reading **six to eleven** pages each.
> Next: **P, C, and T**.

## S07 · Warm Up from a Fixed Page [0:30 · ~70]

**화면 단서:** key "Each page k warms up from a fixed page c(k), the same in every query." · 아래 page 줄 · query 막대 두 개

> **P: page-aligned starts.** Each page *k* warms up from a fixed page, *c of k*: go back *L* pages, then round down to a step of *s*.
> `→ bottom row` *L* is four and *s* is two, so pages eight and nine **both start at page four**.
> `→ query bars` Query one asks for six to nine, query two for eight to thirteen. Both start page eight at page four, so it gets **the same events**.
> *L* comes from the slowest time constant and the allowed error.

## S08 · Fewest Reads [0:30 · ~65]

**화면 단서:** key "A query reads its pages, one warm-up and one start step; none reads fewer." · 왼쪽 막대 (세 색) · 오른쪽 막대 그래프 (m = 1, 2, 3)

> **C: certified fewest reads.**
> `→ bar` A query reads three things: its own *q* pages, one warm-up of *L* pages, and at most one step, *s*. We prove that nothing reads fewer **without stored state**.
> The step depends on *m*, the number of saved states.
> `→ chart` With one state, every page warms up again: **two hundred fifty-six** reads for sixty-four pages. With two, **sixty-nine**. More states just add **logic**.

## S09 · ③ Datapath on the Read Path [0:30 · ~65]

**화면 단서:** key "A datapath beside the flash runs the trigger; firmware sets each start." · 점선 상자 · firmware 상자 · 오른쪽 표 (142 µs)

> **T: triggers in hardware.**
> `→ dashed box` Pages go from flash **straight into a datapath** next to it: the page buffer, the averages, the filter, and the saved states. They skip the processor.
> `→ firmware box` Firmware only sets where each page **starts**.
> `→ table` On the Artix-7 board, at fifty megahertz, one page read took **a hundred forty-two microseconds**, including page open and firmware.

## S21 · ③ Datapath: Slots Keep the Runs [0:25 · ~65]

**화면 단서:** key "Each slot keeps one run across pages; firmware loads it only when a run starts." · 빨간 ▼ 표시 · 오른쪽 표

> Each run keeps its own **slot**.
> `→ red marks` Firmware loads a slot **only when a run starts**. Otherwise, the keep bit holds it.
> A slot frees up just in time for the next run, so **three slots** are enough.
> `→ table` That's **seven percent** more cycles per page. One slot per warm-up page would be **two to four times** bigger.
> Now **Jeehwan** will show you the results.

---

## 발음 메모

**숫자 읽는 법 (화면 값 그대로)**

| 화면 | 읽기 |
|---|---|
| M3.1 | magnitude three (소수점은 말하지 않아도 됨) |
| 33 of 420 | thirty-three days out of four hundred twenty |
| 7.9 % | about eight percent |
| 124× | a hundred and twenty-four times |
| 460 | four hundred sixty |
| 6~11 | six to eleven |
| 256 / 69 | two hundred fifty-six / sixty-nine |
| 50 MHz | fifty megahertz |
| 142 µs | a hundred forty-two microseconds |
| 7 % | seven percent |
| 2~4× | two to four times |

**강세 (대문자 부분을 세게)**
- re-**CUR**-sive
- **DAY**-ta-path
- **MEG**-a-hertz
- **MY**-cro-sec-onds
- **EP**-si-lon
- **AR**-tix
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
| hands the state | passes the state | — |
| Belletti / Nehab | the first one / the second one | 이름을 잘못 읽는 실수를 없앤다. 화면 캡션에 이름이 있다 |
| carries its past | remembers the past | 화면 key 줄과 같은 말로 맞췄다 |
| a false event | fires too early, on nothing | false event는 그림 없이 알아듣기 어렵다 |
| a median of 8 pages, against 1,417 | six to eleven pages each | 화면 ev 문장 (6~11)과 맞췄다. 124배는 S06에서 이미 말한다 |

---

## Q&A에서 자주 나올 질문 (backup 연결)

- "Why not start each page from itself?" → B1
- "Why not a longer continuous warm-up?" → B2
- "How is ε chosen?" → B4
- "How do you differ from prior split recursions?" → B21 (S20 footer 링크)
- "What did you measure and what did you model?" → B20
