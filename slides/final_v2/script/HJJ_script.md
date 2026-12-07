# HJJ script (S19 → S21, 3:30) — 화면을 읽으며 말하는 대본

## 이 대본의 원리 (12/8 다시 맞춤)

**화면을 읽으면 대본이 된다. 외울 것은 장마다 '외울 말' 한두 개뿐이다.**

- 12/8에 **화면 글자를 대본 문장에 맞췄다.** 굵은 글씨는 화면에 그대로 있는 말이다 (숫자는 화면에 숫자로, 식은 기호로 있다). 굵지 않은 말이 외울 말이다
- 장마다 **읽는 순서** (①②③)와 **외울 말** (화면에 없는 짧은 연결 말)만 기억한다
- P · C · T 장은 왼쪽 위에 **P A C T** 칸이 있고, 지금 글자가 칠해져 있다. 그 장은 "P is for …" / "C is for …" / "T is for …"로 시작한다
- 넘기는 말은 오른쪽 아래 회색 **Next: …**에 있다

**연습 방법**
1. 슬라이드만 띄우고 ①②③ 순서로 짚으며 화면 글을 읽는다
2. 장 시작과 끝에 '외울 말'을 붙인다
3. 세 번쯤 하면 대본 없이 된다

정진 구간은 **3:30** (본편 목표 7:45, 8분 안). 분당 약 130단어.

---

## 한눈에: 장마다 읽는 순서

```
 S19  key -> three lines right of the formula -> right labels (blue, red) -> key again
 S20  key -> row 1 Warm-up blocks -> row 2 Carried state -> row 3 red lines -> bottom question
 S06  key -> page 8, Request A, B -> line 4 (33 of 420) -> line 5 + top bar (124x)
 S02  box 1 -> box 2 -> box 3 -> chart (8 vs 1417)
 S07  P badge, key -> step 1 (blue arrow) -> step 2 (red arrow) -> step 3 (query bars) -> formula
 S08  C badge -> two queries (8~11: 9, 9~12: 10) -> "In general" -> sentence -> bottom line (256, 69)
 S09  T badge, key -> arrows (flash ... event list) -> firmware box -> table (142 us)
 S21  two lines on top + dashed line (page 13) -> key line end -> handoff
```

---

## S19 · Background: Where a Trigger Starts [0:30]

**읽는 순서:** ① key 줄 → ② 식 오른쪽 세 줄 → ③ 그래프 오른쪽 (파랑, 빨강) → ④ key 줄 끝

> Thanks, Jeehwan. ① **A recursive trigger remembers the past.**
> ② `→ three lines` **a and ell: short and long averages of energy.** **The trigger fires when a is over k times ell.** **Highlighted: the previous state, so it remembers the past.**
> ③ `→ right labels` Here's a real **earthquake**. **Warmed up from nine o'clock: one event, the quake.** **Started cold at 180 seconds: a false event first.**
> ④ So **where it starts matters**.

**외울 말 (화면에 없음):** Thanks, Jeehwan. · Here's a real earthquake. · So

- ②의 세 문장은 식 오른쪽 세 줄과 같은 말이다 (12/6 화면을 대본에 맞춤). 식 자체는 읽지 않는다

## S20 · Background: Two Prior Fixes [0:30]

**읽는 순서:** ① key 줄 → ② 첫째 줄 → ③ 둘째 줄 → ④ 셋째 줄 (빨간 선) → ⑤ 아래 질문

> ① **Prior fixes split one long run**, in two ways.
> ② `→ row 1` **Warm-up blocks: each block first warms up on the pages before it.**
> ③ `→ row 2` **Carried state: each block starts from where the block before it ended.**
> ④ `→ row 3` But **a float's queries**: **each red line is a query: any start, overlapping, not on block edges.**
> ⑤ **So which page should each query warm up from?**

**외울 말 (화면에 없음):** in two ways · But

- 논문 이름 (Belletti, Nehab)은 말하지 않는다. 줄 이름 (Warm-up blocks, Carried state)으로 가리킨다

## S06 · Observation: The Start Matters [0:25]

**읽는 순서:** ① key 줄 앞부분 → ② 그림의 page 8, Request A, B → ③ 위 ④ 줄 → ④ 위 ⑤ 줄과 맨 위 막대

> ① **Observed: the start changes answers.** Look at **page eight**.
> ② `→ Request A, B` **Request A finds the event.** **Request B misses it.** **Two requests, same page, different events.**
> ③ `→ line ④` **After a lost message, the list we ask for again differs on thirty-three of four hundred twenty days.**
> ④ `→ line ⑤, top bar` **Midnight restart: same answer, far more reads**: **a hundred and twenty-four times as many pages.**

**외울 말 (화면에 없음):** Look at page eight.

## S02 · Our Answer [0:20]

**읽는 순서:** ① 상자 1 → ② 상자 2 → ③ 상자 3 → ④ 그래프 두 숫자

> So here's **our answer**. ① `→ box 1` **Warm up each page from a fixed page.**
> ② `→ box 2` **One answer per page, in every query.**
> ③ `→ box 3` **Fewest reads, proved, built in hardware.**
> ④ `→ chart` A **fixed start** reads about **eight** pages; a **midnight restart**, about **fourteen hundred**.
> Now, **P, C, and T**.

**외울 말 (화면에 없음):** So here's our answer. · Now, P, C, and T.

## S07 · Warm Up from a Fixed Page [0:30]

**읽는 순서:** ① 왼쪽 위 P → key 줄 → ② 아래 줄 1 (파란 화살표) → ③ 줄 2 (빨간 화살표) → ④ 줄 3 (query 막대) → ⑤ As a formula

> ① **P** is for page-aligned starts: **each page k warms up from a fixed page.**
> ② `→ step 1` **Go back L, four pages, so a cold start can fade**: **eight to four, nine to five.**
> ③ `→ step 2` **Then round down to a start, one every s, two pages**: **nine to four**. **So eight and nine share one run.**
> ④ `→ step 3` **The rule uses only k: every query gives page eight the same start, four.**
> ⑤ **As a formula**, that's c of k.

**외울 말 (화면에 없음):** P is for page-aligned starts · that's c of k

- 순서가 "말로 된 규칙 → 예시 → 식"이다 (12/8). 식은 읽지 않고 "that's c of k"로만 가리킨다
- s = 2는 "시작점을 2 page마다 하나"라는 뜻이다. 그래서 page마다 warm-up이 4~5 page다 (page 8은 4, page 9는 5)
- '같은 시작점'은 c(k)가 k만으로 정해지기 때문이다 (Prop. 2). s는 같은 시작점과 상관없고, 동시에 살아 있는 run 수를 줄인다 (S21)
- 물으면: L, s를 정하는 법은 footer의 Backup 23

## S08 · Fewest Reads [0:30]

**읽는 순서:** ① 왼쪽 위 C → ② 두 질의 줄 (8~11, 9~12)과 오른쪽 합계 → ③ In general → ④ 그 밑 문장 → ⑤ 아래 문장 (256, 69)

> ① **C** is for certified fewest reads.
> ② `→ two rows` **Two queries of four pages.** **Eight to eleven: four plus four plus one, nine.** **Nine to twelve: four plus four plus two, ten.**
> ③ `→ In general` **L and s** stay **fixed**; only the query changes. **In general, pages read** at most **q plus L plus s.**
> ④ **No schedule with m saved states reads fewer.**
> ⑤ `→ bottom line` **One saved state needs two hundred fifty-six reads; two need sixty-nine.**

**외울 말 (화면에 없음):** C is for certified fewest reads · only the query changes

- 두 질의 모두 L = 4, s = 2다. L과 s는 trigger 설정으로 정해지고 질의마다 바뀌지 않는다. 바뀌는 것은 질의의 길이 q와 시작 위치뿐이다
- 시작점 위에서 시작하면 (8~11) 앞에 1 page (page 3, filter history), 한 page 늦게 시작하면 (9~12) 2 page (page 4는 시작점으로 내린 몫, page 3은 filter history)가 더 든다. 2가 최악이고 그게 s다
- 그래프는 다른 설정 (q = 64, L = 3, footer)이다. 물으면 "a 64-page query"라고 답한다

## S09 · ③ Datapath on the Read Path [0:25]

**읽는 순서:** ① 왼쪽 위 T → key 줄 → ② 화살표 따라 (Flash → … → Event list) → ③ 아래 firmware 상자 → ④ 표 첫 줄

> ① **T** is for triggers in hardware. **A datapath beside the flash runs the trigger.**
> ② `→ follow the arrows` **Pages** go from the **flash** into the **page buffer**, then **averages**, **filter and recursion**, **saved states**. Out comes the **event list**, **to the link**.
> ③ `→ bottom box` **MCU firmware sets each page's start.**
> ④ `→ table` **Time per page: a hundred forty-two microseconds.**

**외울 말 (화면에 없음):** T is for triggers in hardware · go from … into … then … · Out comes

## S21 · ③ Datapath: Slots Keep the Runs [0:20]

**읽는 순서:** ① 그림 위 두 줄 → 빨간 점선 (page 13) → ② key 줄 끝 → ③ 넘김

> ① `→ top lines` **Each run lives L plus s, six pages: four to warm up, two to answer.** **A new one starts every two pages, so m is three slots**: **page thirteen, three runs at once.**
> ② `→ key line` **Firmware loads it only when a run starts.**
> ③ Jeehwan will now show the board results.

**외울 말 (화면에 없음):** Jeehwan will now show the board results. (key 줄 끝 'it' = 그 slot)

- m = 3인 이유: run 하나가 L + s = 6 page 살고, 2 page마다 새 run이 시작하니 6 / 2 = 3개가 동시에 산다. 반대로 m이 정해지면 s는 그보다 작게 할 수 없다 (s = ⌈L/(m−1)⌉, B23)
- 표 숫자 (LUT, 7 % 등)는 화면에 두고 말하지 않는다

---

## 외울 말 모음 (이것만 외운다)

| 장 | 외울 말 |
|---|---|
| S19 | Thanks, Jeehwan. · Here's a real earthquake. · So |
| S20 | in two ways · But |
| S06 | Look at page eight. |
| S02 | So here's our answer. · Now, P, C, and T. |
| S07 | P is for page-aligned starts · that's c of k |
| S08 | C is for certified fewest reads · only the query changes |
| S09 | T is for triggers in hardware · go from … into … then … · Out comes |
| S21 | Jeehwan will now show the board results. |

---

## 시간이 밀릴 때 (실전용)

시각은 모두 **발표 시작 (표지)부터** 잰다. 지환님 앞 구간은 2:05에 끝난다.
- S06이 끝났을 때 계획은 **3:30**이다. **3:40을 넘었으면** S02는 ①②③만 말하고 "Now, P, C, and T"로 넘긴다
- S09가 끝났을 때 계획은 **5:15**다. **5:25를 넘었으면** S21은 ①과 ③만 말한다
- 정진 구간이 끝나는 목표는 **5:35**다 (앞 구간 2:05 + 정진 3:30)

---

## 발음 메모

**숫자 읽는 법 (화면 값 그대로)**

| 화면 | 읽기 |
|---|---|
| 09:00 | nine o'clock |
| 180 s | a hundred eighty seconds |
| 33 of 420 | thirty-three of four hundred twenty |
| 124× | a hundred and twenty-four times |
| 8 / 1417 | about eight / about fourteen hundred |
| 256 / 69 | two hundred fifty-six / sixty-nine |
| 142 µs | a hundred forty-two microseconds |
| 7 % | seven percent |

**강세 (굵은 부분을 세게)**
- re-**CUR**-sive
- **DAY**-ta-path
- **MY**-cro-sec-onds
- **FIRM**-ware
- **AV**-er-a-ges

**논문 이름은 말하지 않는다**
- S20에서 선행 논문은 줄 이름 (Warm-up blocks, Carried state)으로 가리킨다. 저자와 연도는 줄 이름 밑 작은 글씨에 있다
- 질문에서 이름을 물으면 "It's on the slide" 하고 가리키거나, Backup 21로 넘긴다

**8분에 맞추며 말하지 않는 것 (화면에는 있음)**

| 화면에 있지만 말하지 않는 것 | 질문이 오면 |
|---|---|
| S19 식의 글자 (a, ℓ, T), M3.1 | 화면 그대로 |
| S06 아래 문장의 7.9 % | 화면 그대로 |
| S02 아래 문장 (460, 6~11, 1/124) | 지환님 S10 |
| S07 query 범위 (6~9, 8~13) | 화면 그대로 |
| S08 아래 회색 글씨 (page 3, 4), footer | 화면 그대로 |
| S08 m = 3, 4 막대, LUT 숫자 | 화면 그대로 |
| S09 표의 50 MHz, Artix-7 | 화면 그대로 |
| S21 표 숫자, 2~4× | 화면 그대로 |

---

## Q&A에서 자주 나올 질문 (backup 연결)

- "Why not start each page from itself?" → B1
- "Why not a longer continuous warm-up?" → B2
- "Where do L and s come from?" → B23 (S07 footer)
- "How is ε chosen?" → B4
- "How do you differ from prior split recursions?" → B21 (S20 footer 링크)
- "What did you measure and what did you model?" → B20
