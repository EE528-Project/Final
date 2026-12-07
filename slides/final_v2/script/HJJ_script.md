# HJJ script (S19 → S21, 3:30) — 화면을 읽으며 말하는 대본

## 이 대본의 원리 (12/6 다시 씀)

**대본을 통째로 외우지 않는다. 화면을 정해진 순서로 읽고, 화면 단어에 짧은 연결어만 붙인다.**

- 대본의 **굵은 글씨 = 화면에 그대로 있는 단어**다. 화면을 보면 굵은 부분이 보이므로 외울 필요가 없다
- 외울 것은 두 가지뿐이다:
  1. **읽는 순서** (장마다 ①②③, 대개 위 → 아래, 왼 → 오)
  2. **연결어** (굵지 않은 짧은 말: "Here's", "Then", "So", "But", "Look at")
- 화면 글자도 대본에 맞췄다 (12/6): S07 "multiple" → "then down to a step", S09 "Statistics" → "Averages", S08 아래 문장 "re-warms" → "warms up every page again"

- **넘기는 말은 화면 오른쪽 아래 'Next: …'에 있다** (12/6). 장 끝에서 그 회색 글씨를 보고 다음 장으로 넘어가는 말을 한다 (예: S02 'Next: P, C and T', S21 'Next: Jeehwan · the board')

- **12/8 영어 점검:** 문법이 틀리거나 어색한 곳을 고쳤다 (예: 'reads 124 times the pages' → 'as many pages', 're-asked list' → 'the list we ask for again', 'An event is when…' → 'The trigger fires when…', 'P: …' → 'P is for …'). 글자 그대로의 목록 대신 짧은 완전한 문장, 장마다 분당 150단어 이하

**연습 방법**
1. 슬라이드만 띄우고 ①②③ 순서로 손가락으로 짚는다
2. 짚은 곳의 굵은 단어를 읽고 연결어를 붙인다
3. 막히면 이 문서를 본다. 세 번쯤 하면 순서가 손에 붙는다

12/6 발표 공지 (팀당 8분, `../NOTICE_1216.md`)에 맞춰 정진 구간은 **3:30**이다 (12/8: 8분 안이면 되므로 본편 목표 7:45, S07 · S20에 5초씩 더 줌). 분당 약 130단어라 천천히 말해도 들어간다.

---

## 한눈에: 장마다 읽는 순서

```
 S19  key -> three lines right of the formula -> right labels (warmed up / started cold) -> key again
 S20  key -> row 1 Warm-up blocks -> row 2 Carried state -> row 3 A float's queries -> bottom question
 S06  page 8 -> Request A -> Request B -> line 4 (33 of 420) -> line 5 + top bar (midnight, 124x)
 S02  box 1 -> box 2 -> box 3 -> chart (8 vs 1417)
 S07  key -> step 1 (blue arrow) -> step 2 (red arrow) -> step 3 (query bars) -> formula
 S08  example (pages 9~12) -> "In general" -> sentence under it -> chart (256, 69)
 S09  key -> arrows (flash ... event list) -> firmware box -> table (142 us)
 S21  two lines on top -> dashed line (page 13) -> red marks -> handoff
```

---

## S19 · Background: Where a Trigger Starts [0:30]

**읽는 순서:** ① key 줄 → ② 식 오른쪽의 세 줄 (위 → 아래, 화면 그대로 읽는다) → ③ 그래프 오른쪽 두 줄 (파랑, 빨강) → ④ key 줄 끝

> **Thanks, Jeehwan.** ① **A recursive trigger remembers the past.**
> ② `→ three lines` **A and ell** are the **short and long averages of** the **energy**. The trigger fires **when a is over k times ell**. The **highlighted** part is **the previous state, so it remembers the past**.
> ③ `→ right labels` Here's a real **earthquake**. **Warmed up from nine o'clock**, it finds **one event: the quake**. **Started cold at 180 seconds**, it fires **a false event first**.
> ④ So **where it starts matters**.

- ②의 세 문장은 식 오른쪽 세 줄과 같은 말이다 (12/6 화면을 대본에 맞춤). 식 자체는 읽지 않는다

## S20 · Background: Two Prior Fixes [0:30]

**읽는 순서:** ① key 줄 앞부분 → ② 첫째 줄 이름과 설명 → ③ 둘째 줄 → ④ 셋째 줄 (빨간 선) → ⑤ 아래 질문

> ① **Prior fixes split one long run** into blocks, in two ways.
> ② `→ row 1` **Warm-up blocks**: each block first **warms up on the pages before it**.
> ③ `→ row 2` **Carried state**: each block **starts from** where **the block before** it **ended**.
> ④ `→ row 3` But **a float's queries** are these **red lines**: **any start, overlapping, not on block edges**.
> ⑤ **So which page should each query warm up from?**

- 논문 이름 (Belletti, Nehab)은 말하지 않는다. 줄 이름 (Warm-up blocks, Carried state)으로 가리킨다

## S06 · Observation: The Start Matters [0:30]

**읽는 순서:** ① 그림의 page 8 → ② Request A 줄 → ③ Request B 줄 → ④ 위 ④ 줄의 작은 글씨 → ⑤ 위 ⑤ 줄과 그림 맨 위 막대

> We **observed** two things.
> ① `→ page 8` Look at **page eight**.
> ② `→ Request A` **Request A** starts warming up early and **finds the event**.
> ③ `→ Request B` **Request B** starts later and **misses it**. **Same page, different events.**
> ④ `→ line 4` **After a lost message**, the list we ask for again **differs on thirty-three of four hundred and twenty days**.
> ⑤ `→ line 5, top bar` A **midnight restart** gives the **same answer**, but reads **far more**: **a hundred and twenty-four times** as many pages.

## S02 · Our Answer [0:20]

**읽는 순서:** ① 첫째 상자 → ② 둘째 상자 → ③ 셋째 상자 → ④ 오른쪽 그래프의 두 숫자

> So here's **our answer**.
> ① `→ box 1` **Warm up each page from a fixed page.**
> ② `→ box 2` Then you get **one answer per page, in every query**.
> ③ `→ box 3` With the **fewest reads**, **proved**, and built **in hardware**.
> ④ `→ chart` A **fixed start** reads about **eight** pages. A **midnight restart**, about **fourteen hundred**.
> Now, **P, C, and T**.

## S07 · Warm Up from a Fixed Page [0:30]

**읽는 순서:** ① key 줄 → ② 그림 아래 줄 1 (파란 화살표) → ③ 줄 2 (빨간 화살표) → ④ 줄 3 (위 두 query 막대) → ⑤ "As a formula"

> ① **P** is for **page-aligned starts**.
> ② `→ step 1, blue arrow` First, go **back L**, **four pages**, **so a cold start** can **fade**: **page eight goes to four**, nine to five.
> ③ `→ step 2, red arrow` Then round **down to a start**, **one every s**, **two pages**: **nine** drops **to four**. So **eight and nine share one run**.
> ④ `→ step 3, query bars` **The rule uses only k**, so **every query gives page eight the same start, four**.
> ⑤ `→ formula` **As a formula**, that's c of k.

- 순서가 "말로 된 규칙 → 예시 → 식"이다 (12/8). 식은 읽지 않고 "that's c of k"로만 가리킨다
- s = 2는 "시작점을 2 page마다 하나"라는 뜻이다. 그래서 page마다 warm-up이 4~5 page다 (page 8은 4, page 9는 5)
- '같은 시작점'은 c(k)가 k만으로 정해지기 때문이다 (Prop. 2). s는 같은 시작점과 상관없고, 동시에 살아 있는 run 수를 줄인다 (S21)
- 물으면: L, s를 정하는 법은 footer의 Backup 23

## S08 · Fewest Reads [0:25]

**읽는 순서:** ① key 줄 → ② 왼쪽 예시 (pages 9~12, 칸 3~12) → ③ "In general" 줄 → ④ 그 밑 문장 → ⑤ 오른쪽 그래프 (1, 2)

> ① **C** is for **certified fewest reads**.
> ② `→ example` Say **a query asks** for **pages nine to twelve**. It reads **four asked** pages, **four** for **warm-up**, and **two** for the start step: **ten**.
> ③ `→ In general` **In general**, at most **q plus L plus s**.
> ④ And **no schedule with m saved states** can **read fewer**.
> ⑤ `→ chart` **One saved state** needs **two hundred fifty-six**; **two** need **sixty-nine**.

- 예시의 s = 2 page: page 4 (시작점으로 내림)와 page 3 (filter history). 화면 회색 작은 글씨에 있다
- 그래프는 다른 설정 (q = 64, L = 3, footer)이다. 물으면 "a 64-page query"라고 답한다

## S09 · ③ Datapath on the Read Path [0:25]

**읽는 순서:** ① key 줄 → ② 그림의 화살표를 따라 (Flash → Page buffer → Averages → Filter, recursion → Saved states → Event list) → ③ 아래 firmware 상자 → ④ 오른쪽 표 첫 줄

> ① **T** is for **triggers in hardware**. **A datapath beside the flash runs the trigger.**
> ② `→ follow the arrows` **Pages** go from the **flash** into the **page buffer**, then through the **averages**, the **filter and recursion**, and the **saved states**. Out comes the **event list**, sent **to the link**.
> ③ `→ bottom box` The **firmware** only **sets each page's start**.
> ④ `→ table` Each page takes **a hundred forty-two microseconds**.

## S21 · ③ Datapath: Slots Keep the Runs [0:20]

**읽는 순서:** ① 그림 위 두 줄과 빨간 점선 (page 13) → ② 빨간 ▼ → ③ 넘김

> ① `→ top lines` Each **run lives L plus s** pages, **six** here: **four** to **warm up**, **two** to **answer**. A new **one starts every two pages**, so we need **three slots**, as at **page thirteen**.
> ② `→ red marks` The **firmware loads a** slot only when its run begins.
> ③ Jeehwan will now show **the board results**.

- m = 3인 이유: run 하나가 L + s = 6 page 살고, 2 page마다 새 run이 시작하니 6 / 2 = 3개가 동시에 산다. 반대로 m이 정해지면 s는 그보다 작게 할 수 없다 (s = ⌈L/(m−1)⌉, B23)
- 표 숫자 (LUT, 7 % 등)는 화면에 두고 말하지 않는다

---

## 연결어 모음 (외울 것은 이것뿐)

| 장 | 연결어 |
|---|---|
| S19 | (화면 세 줄을 문장으로) · "The trigger fires when…" · "Here's a real earthquake." · "it finds… / it fires…" · "So…" |
| S20 | "…into blocks, in two ways." · "But…are these red lines" |
| S06 | "We observed two things." · "Look at…" · "starts early / starts later" · "the list we ask for again" · "as many pages" |
| S02 | "So here's…" · "Then you get…" · "With the…, proved, and built in hardware." · "Now, P, C, and T." |
| S07 | "First, go back…, so a cold start can fade" · "Then round down to a start" · "So eight and nine share one run." · "As a formula, that's c of k." |
| S08 | "Say a query asks for…" · "It reads…, and two for…: ten." · "In general, at most…" · "And no schedule…" · "One saved state needs…; two need…" |
| S09 | "T is for…" · "go from the…into the…, then through…" · "Out comes…, sent to…" · "Each page takes…" |
| S21 | "Each run lives…, six here" · "so we need three slots, as at…" · "only when its run begins." · "will now show the board results." |

---

## 시간이 밀릴 때 (실전용)

시각은 모두 **발표 시작 (표지)부터** 잰다. 지환님 앞 구간은 2:05에 끝난다.
- S06이 끝났을 때 계획은 **3:35**다. **3:45를 넘었으면** S02는 ①②③만 말하고 "Next: P, C, and T"로 넘긴다
- S09가 끝났을 때 계획은 **5:15**다. **5:25를 넘었으면** S21은 ①과 ④만 말한다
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
| S07 규칙 줄 (back L, step s), query 범위 | 화면 그대로 |
| S06 아래 문장의 7.9 % | 화면 그대로 |
| S02 아래 문장 (460, 6~11, 1/124) | 지환님 S10 |
| S07 query 범위 (6~9, 8~13) | 화면 그대로 |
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
