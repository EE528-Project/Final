# HJJ script (S19 → S21, 3:30) — 화면을 읽으며 말하는 대본

## 이 대본의 원리 (12/11 승인된 덱에 다시 맞춤)

**화면을 읽으면 대본이 된다. 외울 것은 장마다 '외울 말' 한두 개뿐이다.**

- 굵은 글씨는 화면에 그대로 있는 말이다 (숫자는 화면에 숫자로, 식은 기호로 있다). 굵지 않은 말이 외울 말이다
- 장마다 **읽는 순서** (①②③)와 **외울 말** (화면에 없는 짧은 연결 말)만 기억한다
- 장마다 **첫 문장은 화면 글 그대로** (제목 또는 key 줄)다. P · C · T 장은 왼쪽 위 **P A C T** 칸의 칠해진 글자로 시작한다
- 넘기는 말은 오른쪽 아래 회색 **Next: …**에 있다
- 용어는 하나로: **slot** (run 하나의 state를 담는 register), **run** (시작 page에서 앞으로 가는 trigger 계산 한 줄기). 'saved state'라고 말하지 않는다
- 두 가지 공유를 섞지 않는다: **s page가 warm-up 하나를 같이 쓴다** (S07), **slot들이 page 읽기 한 번을 같이 쓴다** (S21). **run끼리 state는 나누지 않는다**

**연습 방법**
1. 슬라이드만 띄우고 ①②③ 순서로 짚으며 화면 글을 읽는다
2. 장 시작과 끝에 '외울 말'을 붙인다
3. 세 번쯤 하면 대본 없이 된다

정진 구간은 **3:30** (본편 목표 7:45, 8분 안). '>' 줄은 모두 약 510단어다. 연결 말을 넣어 자연스럽게 한 대신 조금 길어서, **분당 140단어** (또렷한 보통 속도)로 약 3:39, 135단어면 약 3:47다. 연습에서 늦으면 '시간이 밀릴 때'의 줄임을 쓴다.

---

## 한눈에: 장마다 읽는 순서

```
 S19  title -> key -> three lines right of the formula -> right labels (blue, red)
 S20  key -> row 1 -> row 2 -> row 3 (red lines) -> bottom question
 S06  key -> line 4 + Request A, B -> small line (33 of 420) -> line 5 (124x)
 S02  title, key -> box 3 -> chart (8 vs 1417) -> "In three parts: P, C, and T"
 S07  title "P: ..." -> key -> step 1 -> step 2 -> step 3
 S08  title "C: ..." -> key -> two queries (9, 10) -> "In general" + proof line
 S09  title "T: ..." -> key -> arrows (flash ... event list) -> bottom line (142 us)
 S21  key -> top lines (6 pages, every 2, 3 slots) -> bottom line -> handoff
```

---

## S19 · Background: How a Recursive Trigger Works [0:30]

**읽는 순서:** ① 제목 → ② key 줄 → ③ 식 오른쪽 세 줄 → ④ 그래프 오른쪽 (파랑, 빨강)

> ① First, **how a recursive trigger works**.
> ② **A recursive trigger remembers the past, so where it starts matters.**
> ③ **a and ell** are the **short and long averages of energy**, and **the trigger fires when a is over k times ell**. The **highlighted** terms are **the previous state**.
> ④ On a real **earthquake**, **warmed up from nine o'clock**, it finds **one event, the quake**. But **started cold at a hundred eighty seconds**, it fires **a false event first**.

**외울 말 (화면에 없음):** First, · On a real · But

- 식 자체는 읽지 않는다. 오른쪽 세 줄이 식의 뜻이다
- 노란 표시 = 이전 state. 같은 노란색이 Backup 8 (state가 무엇인가)에 다시 나온다

## S20 · Background: Two Prior Fixes [0:25]

**읽는 순서:** ① key 줄 → ② 첫째 줄 → ③ 둘째 줄 → ④ 셋째 줄 (빨간 선) → ⑤ 아래 질문

> ① **Prior fixes split one long run**, but **a float's queries don't line up with it**.
> ② With **warm-up blocks**, **each block first warms up on the two pages before it**.
> ③ With **carried state**, **each block starts from where the block before it ended**.
> ④ But **each red line is a query**: **any start**, **overlapping**.
> ⑤ **So where should each warm-up start?**

**외울 말 (화면에 없음):** With … · But

- 논문 이름 (Belletti, Nehab)은 말하지 않는다. 줄 이름 (Warm-up blocks, Carried state)으로 가리킨다. 물으면 footer의 Backup 31

## S06 · Observation: The Start Matters [0:25]

**읽는 순서:** ① key 줄 → ② ④ 줄과 그림 (Request A, B) → ③ ④ 줄 밑 작은 글씨 → ④ ⑤ 줄

> ① And in practice, **the start changes answers, and restarting costs reads**.
> ② **Two requests** on the **same page** get **different events**: **A finds the event**, **B misses it**.
> ③ **After a lost message, the list we ask for again differs on thirty-three of four hundred twenty days**.
> ④ And a **midnight restart** gives the **same answer**, but with **far more reads**: **a hundred twenty-four times as many pages**.

**외울 말 (화면에 없음):** And in practice · And

## S02 · Our Answer [0:20]

**읽는 순서:** ① 제목 → key 줄 → ② 상자 3 → ③ 그래프 두 숫자 → ④ 넘김

> ① So here's **our answer**: **fix where each page's warm-up starts**, for **one answer per page** and the **fewest reads**.
> ② We **proved** it, and **built** it **in hardware**.
> ③ A **fixed start** reads about **eight** pages, not **fourteen hundred**.
> ④ In three parts: **P, C, and T**.

**외울 말 (화면에 없음):** So here's · for · not · In three parts

- 그래프: 점 하나 = 질의 하나 (지진 23개 × trigger 설정 12개 = 276, footer). y축은 log 눈금 (한 칸 10배), 검은 줄은 중앙값 (8, 1417). 점의 좌우 흩어짐은 겹치지 않게 한 것이라 뜻이 없다
- 아래 줄의 1/124는 질의마다 비율을 낸 뒤의 중앙값이다. 두 중앙값을 나누면 약 177이라, 물으면 "the median of per-query ratios"

## S07 · P: Page-Aligned Starts [0:30]

**읽는 순서:** ① 제목 → key 줄 → ② step 1 (파란 화살표) → ③ step 2 (분홍 화살표) → ④ step 3

> ① **P** stands for **page-aligned starts**. **Each page k warms up from a fixed page, c of k, the same in every query.**
> ② First, **go back L**, **four** pages here, **so a cold start can fade**: **eight to four, nine to five**.
> ③ **Then round down to a start**, one **every s**, **two** pages here. So **nine** also goes **to four**, and **eight and nine share one run and its warm-up**.
> ④ Since **the rule uses only k**, **every query gives page eight the same start: four**.

**외울 말 (화면에 없음):** stands for · First · here · So · Since

- 식 (As a formula)은 읽지 않는다. 가리키며 "that's c of k"만 해도 된다
- s의 역할: 시작점을 s page마다 하나로 둔다. 그래서 s page가 run 하나와 warm-up 한 번을 같이 쓴다 (공유 1)
- 같은 시작점은 c(k)가 k만으로 정해지기 때문이다. s는 '같은 답'과는 상관없고, 동시에 살아 있는 run 수를 정한다 (S21)
- 물으면: L, s의 식은 footer의 Backup 4, L만 자세히는 Backup 5

## S08 · C: Certified Fewest Reads [0:30]

**읽는 순서:** ① 제목 → key 줄 → ② 두 질의 줄 (8~11, 9~12)과 합계 → ③ In general과 그 아래 Proof 줄

> ① **C** stands for **certified fewest reads**: **a query reads one step, one warm-up and its pages**, **the fewest for m slots**.
> ② For example, **eight to eleven** reads **nine** pages; **nine to twelve** **rounds down** one more, so **ten**.
> ③ **In general**, a query reads at most **s plus L plus q** pages, and we **proved** that **none reads fewer without state saved in advance**.

**외울 말 (화면에 없음):** stands for · For example · so

- "the fewest for m slots" = 논문 Prop. 3: 같은 답 (R), 저장 없음, L page warm-up, page마다 한 번 읽기, run ≤ m개인 어떤 방식도 q + L + ⌈L/(m−1)⌉보다 적게 못 읽는다. checkpoint는 q + 1이라고 물으면: "That stores state per setting; with nothing saved in advance, none reads fewer." (Backup 3) "우리도 state를 저장하나?"라고 물으면: "We save nothing; slots hold state only during a query." (Backup 8)
- 두 질의 모두 L = 4, s = 2다. L, s, m은 설계에서 고정이고 질의마다 바뀌는 것은 q와 시작 위치뿐이다 (Backup 9)
- s 칸 = filter history 1 page (회색 빗금) + 시작점으로 내린 몫 (0 … s − 1, 분홍). 8~11은 (1+0), 9~12는 (1+1)이고 1+1 = 2 = s가 최악이다
- 빗금 page 3은 16-tap filter를 채울 마지막 15 sample만 준다. recursion은 page 4에서 차갑게 시작한다. 물으면: "Page three only fills the filter; the recursion itself starts cold on page four."
- 막대 그래프는 다른 설정 (인접한 64 page, L = 3)이다. slot은 인접한 page를 물을 때만 읽기를 줄인다. page 하나나 흩어진 page는 slot 수와 무관하다 (Backup 11)

## S09 · T: Triggers in Hardware [0:25]

**읽는 순서:** ① 제목 → key 줄 → ② 화살표 따라 (Flash → … → Event list) → ③ 아래 줄

> ① **T** stands for **triggers in hardware**. **A datapath beside the flash runs the trigger**, and **firmware sets each start**.
> ② **Pages** go from the **flash** into the **page buffer**, then through the **averages**, the **filter and recursion**, and the **slots**. The output is the **event list** for the **link**.
> ③ That takes **a hundred forty-two microseconds per page**, **firmware included**.

**외울 말 (화면에 없음):** go from … into, then through · The output is … for the · That takes

- page buffer는 BRAM 하나, page 하나다. page가 그 안을 흘러 지나가므로 질의가 길어도 buffer는 모자라지 않는다 (Backup 15)
- footer: "m: slots; each slot holds one run's state". 다음 장에서 slot을 설명한다

## S21 · T: Slots Keep the Runs [0:25]

**읽는 순서:** ① key 줄 → ② 그림 위 두 줄 → ③ 아래 줄 → ④ 넘김

> ① So what is the role of a slot? **Each slot keeps one run**, and **overlapping runs share every page read**.
> ② **Each run lives six pages: four to warm up, two to answer.** **With three slots, a new one starts every two pages**, like a pipeline: while one run answers, the next two warm up.
> ③ So we **read adjacent pages once**, with **half the start step** of **two**. **Scattered pages gain nothing.**
> ④ Now, Jeehwan will show our board results. (천천히, 힘주어)

**외울 말 (화면에 없음):** So what is the role of a slot? · like a pipeline: while one run answers, the next two warm up · So we · Now, Jeehwan

- 공유 2: page를 한 번 읽어 살아 있는 run 모두에 먹인다. run끼리 state는 나누지 않는다 (각 run은 자기 시작점에서 차갑게 시작)
- 인과 순서: m = 3은 설계에서 고른 값이고 (hardware, Backup 10), 그래서 s = ⌈L/(m−1)⌉ = 2 page마다 새 run을 시작할 수 있다 (pipeline). '3개가 살아 있으니 3 slot'이라고 말하지 않는다 (순환). m = 2와 비교하면 시작점 간격 (start step)이 절반이다 (기본 L = 22에서 22 → 11 page, +429 LUT)
- 색: warm-up (L) 남색, 답하는 구간 (s) 분홍, S07 · S08과 같다. ▼는 firmware가 slot을 채우는 때 (run 시작)
- 표 숫자는 화면에 두고 말하지 않는다. 물으면 Backup 6 (run), 7 (기록 맨 앞), 8 (state), 10 (기준), 11 (언제 도움)

---

## 외울 말 모음 (이것만 외운다)

| 장 | 외울 말 |
|---|---|
| S19 | First, · On a real · But |
| S20 | With … · But |
| S06 | And in practice · And |
| S02 | So here's · for · not · In three parts |
| S07 | stands for · First · here · So · Since |
| S08 | stands for · For example · so |
| S09 | go from … into, then through · The output is … for the · That takes |
| S21 | So what is the role of a slot? · like a pipeline: while one run answers, the next two warm up · So we · Now, Jeehwan |

---

## 시간이 밀릴 때 (실전용)

시각은 모두 **발표 시작 (표지)부터** 잰다. 지환님 앞 구간은 2:05에 끝난다.
- S06이 끝났을 때 계획은 **3:25**다. **3:35를 넘었으면** S02는 ①과 ④만 말한다
- S09가 끝났을 때 계획은 **5:10**이다. **5:20을 넘었으면** S21은 ①, ③, ④만 말한다
- 정진 구간이 끝나는 목표는 **5:35**다 (앞 구간 2:05 + 정진 3:30)

---

## 발음 메모

**숫자 · 기호 읽는 법 (화면 값 그대로)**

| 화면 | 읽기 |
|---|---|
| 09:00 | nine o'clock |
| 180 s | a hundred eighty seconds |
| 33 of 420 | thirty-three of four hundred twenty |
| 124× | a hundred twenty-four times |
| 8 / 1417 | about eight / about fourteen hundred |
| c(k) | c of k |
| s + L + q | s plus L plus q |
| 64 adjacent pages | sixty-four adjacent pages (ad-JAY-sent) |
| 256 / 69 | two hundred fifty-six / sixty-nine |
| 142 µs | a hundred forty-two microseconds |
| m = 3 | m equals three |
| ε = 0.005 | epsilon, point zero zero five |
| 429 LUT | four hundred twenty-nine L-U-Ts |

**강세 (굵은 부분을 세게)**
- re-**CUR**-sive · **DAY**-ta-path · **MY**-cro-sec-onds · **FIRM**-ware · **AV**-er-a-ges
- ad-**JA**-cent · over-**LAP** (동사) · **SCAT**-tered · **SER**-ti-fied · page-a-**LIGNED** (g 소리 없음)

**헷갈리기 쉬운 발음**
- **ℓ (긴 평균)과 L (warm-up 길이)은 둘 다 "ell"이다.** S19에서는 "the short and long averages"를 붙이고, S07부터는 "go back L, four pages"처럼 page를 붙인다. 질문에서 헷갈리면 "lowercase ell is the long average; capital L is the warm-up"
- **k도 두 개다:** S19의 k (문턱, "k times ell")와 S07의 k (page 번호). S07에서는 "page k"라고 말한다
- "**a hundred twenty-four times as many pages**": "a hundred twenty-four times" 다음에 쉬고 "as many pages"

**8분에 맞추며 말하지 않는 것 (화면에는 있음)**

| 화면에 있지만 말하지 않는 것 | 질문이 오면 |
|---|---|
| S19 식의 글자 (a, ℓ, T), M3.1, 아래 줄 | 화면 그대로 |
| S06 아래 문장의 7.9 % | Backup 2 |
| S02 아래 문장 (460, 6~11, 1/124) | 지환님 S10 |
| S07 query 범위 (6~9, 8~13), 식 | Backup 4 |
| S08 회색 작은 글씨, 'Proved: none reads fewer without state saved in advance.' (논문 Prop. 3), 막대의 LUT | Backup 9, 11 |
| S09 표의 50 MHz, Artix-7 | Backup 15 |
| S21 표 숫자 | Backup 6, 8, 10 |

---

## Q&A: backup 답변 (정진 담당)

**쓰는 법:** 질문이 오면 backup 목록 (1/2, 2/2)에서 그 장을 누르거나, 본편 footer의 Backup 링크를 누른다. 장 오른쪽 위 **← Backup list**로 목록에 돌아간다. 장을 띄운 뒤 아래 두세 문장을 말하고, 나머지는 화면을 가리킨다. 굵은 글씨는 그 장 화면에 있는 말이다.

**정진 담당:** B1~B11 (Method, 기록 맨 앞 page는 B7), B15, B16, B17 (③ Datapath, page path, ④ Firmware), B24, B25, B27, B29, B31
**지환님 담당:** B12~B14, B18~B23, B26, B28, B30, B32. 이 장들의 질문이면 "Jeehwan will take this one."

### B1 · "Why not start each page from itself?"
> **A recursive trigger then loses its warm-up and its events.** On the earthquake of slide six, a **page-local start** fires **a false event first**; a warm-up start finds **the quake only**. **An event on the page raises its own starting long average, so the threshold rises.** It reads only **q** pages, but its loss can't be predicted.

### B2 · "Why not a longer continuous warm-up?"
> **Overlapping requests then disagree on seven point nine percent of station-days.** A continuous warm-up **depends on its start**. **A longer warm-up shrinks the start error but not to zero: events near the threshold flip.** A **midnight restart** agrees too, but reads **a hundred twenty-four times the pages**.

### B3 · "Why not store every setting's state?"
> **A checkpoint grid costs forty-eight bytes per page for each setting.** **A checkpoint is exact only on its grid: no other band, detector or time constant.** **Its write cost pays off only above about a hundred to three hundred lookups a day.** The fixed start **stores nothing**, and the setting can be **chosen later**.

### B4 · "Where do L and s come from?" (S07 footer)
> On the left is the example of slide eleven, and **the colors match the formulas**. **c of k: go back L, then down to a start.** **L: warm up until the start error is below epsilon.** **s: the step m slots allow.** So **pages read are at most s plus L plus q**, where **s is one history page plus the round-down**. The bottom lines show the **start error**, the part that fades during the warm-up.

### B5 · "How is L set?"
> **L is the number of pages until the start error is below epsilon, from the slowest time constant.** **Each sample keeps one minus alpha of the start error**, so **one page multiplies it by about point seven eight**. The slowest time constant is four pages, so **at epsilon point zero zero five, L is twenty-two**; at point zero five, twelve. **It depends only on the time constant and epsilon, not on the query or the signal.**

### B6 · "What is a run?" (S21 footer)
> **A run is one pass of the trigger from a start page forward, in one slot.** The run started at **page four** takes its filter history from **page three**, warms up on **pages four to seven** and answers **pages eight and nine**. **Each run uses L plus s plus one pages, but a query reads each page once for every live run.**

### B7 · "What happens for the first pages of the record?" / "Page zero has no warm-up. How does it work?"
> **Before page L, runs start at page zero: a shorter warm-up, the same in every query.** The rule gives a start **before page zero**, so **it is moved to page zero: there is no earlier data.** **Page three warms up three pages**, page zero none, and **the filter starts from zeros**. **They warm up less, but start at the same page in every query**, so the answers still repeat. **Pages zero to four asked: one run from page zero, five reads, no history page.**

### B8 · "What does a run's state hold?"
> **Per run: a baseline, a long and a short average, thirty-two bits each; the rest is shared.** They are the a and ell of slide six, plus the baseline. **Yellow is what a slot keeps between pages**; each run has its own. **Grey is the filter window, one copy for all runs.** The threshold, the taps and the time constants come with the request. **Firmware fills a slot when its run starts; nothing is kept between queries.**

### B9 · "What do s, L, q and m each do?" (S08 footer)
> **Only q comes from the query; s, L and m are fixed in the design.** **s pages share one run; L is the warm-up; m is the number of runs alive at once.** **Two kinds of sharing: s pages share one warm-up; slots share each page read among runs.** **Runs never share state**, so every query gets the same answer.

### B10 · "How were epsilon, L, s and m chosen?" / "What is the criterion?"
> **Only epsilon and m are choices; L and s follow.** Each row is a need, a criterion, a value and the check. Epsilon makes **events match streaming**: **point zero zero five**, **set on one sample first**, and the new windows gave **J above point nine nine nine**. **L follows from the slowest time constant**, **s is the smallest step for m slots**, and the board **never read more than s plus L plus q**. **m equals three costs four hundred twenty-nine LUTs.** **Energy is no criterion**, and **m equals three helps only long adjacent queries**, which we did not measure.

### B11 · "When does our design help?" / "Why three slots?" / "Are scans common?"
> **Every query gets the same answers; slots cut reads only for adjacent pages.** **Scattered pages need a run each, so slots don't help**; **sixty-four adjacent pages** take **two hundred fifty-six** reads with one slot and **sixty-eight** with three. We took three because at L of twenty-two it halves the start step, twenty-two pages to eleven. (scan이 많냐고 물으면) **Known float requests are two hundred forty seconds, about five pages; scans are assumed, with no request logs.**

### B15 · "What is inside the datapath?" / "Does a long query fit the buffer?" / "Are three slots three buffers?"
> **One buffer holds one page; every live run reads it there.** **Pages stream through it, so any q fits.** **Three slots are three sets of thirty-two-bit registers, not three buffers**; each keeps a run between pages. **The fifteen-sample filter window also carries over, and events wait in a sixty-four-entry FIFO.** The **sixty-four pages** and **L up to fifteen** are **prototype limits, not the datapath's**.

### B16 · "Is the page buffer the same BRAM as the flash?" / "What carries a page, step by step?"
> **Two memories: a sixty-four-page flash emulator and a one-page buffer in the datapath.** The host **loads sixty-four pages** into the emulator, **sixty-four BRAMs**. A read **waits fifty microseconds** for the page to open, then **the DMA moves it on the flash's own port**, not the bus. **The page buffer, one BRAM in the datapath, keeps the page**, written once; **passes one to three** replay it through the filter and the slots. **Events wait in the FIFO** for the firmware. **They are separate BRAMs: the emulator stands in for flash; the buffer belongs to the datapath.**

### B17 · "What does the firmware do?"
> **It sets each run's start and collects the events.** **For each page it takes the start c of k and the slot of that run.** **It loads a start state only when a run begins; otherwise the slot keeps its state.** With three slots a page takes **six thousand five hundred six cycles**, against **six thousand seventy-nine** for a page-local start.

### B24 · "What exactly does bit-exact mean?"
> **The board's event list equals the PC model's, bit for bit, in every request.** **One extra event, or one sample off, fails.** It's possible because **all arithmetic is fixed point: equal inputs, equal bits.** It shows the board computes the model; agreement with streaming is **J**, on slide fifteen.

### B25 · "How general is it?"
> **The guarantees hold for any signal; accuracy was checked on float-like signals.** **Same answers, fewest reads** hold for **any signal: no signal values used** in the proofs. **Same events as streaming** was checked on **float signals: pressure, hydrophones**. **Not tested: a float's own record, drift and flow noise, NAND, Iridium.** **Other nodes keep the guarantees; accuracy needs their data.**

### B27 · "What did you measure, and what did you model?"
> **Answers and reads are measured; energy and the link are modeled.** The table says which, row by row: the board gives **answers, pages read and cycles**; flash timing is **emulated**; energy comes from **datasheets** and the **post-layout chip**. How the energy is computed is in Backup twenty-nine.

### B29 · "Where do the energy numbers come from?" / "Did you measure power?"
> **Nothing is metered: board counts times datasheet energy per page or cycle.** The board counts **page reads** and **cycles**. A flash read costs **nine point seven to thirty-one microjoules** a page from the datasheet; firmware is **a hundred fifty-six picojoules a cycle** on an **nRF52840**; the datapath comes from the **sky130 post-layout** power. The **FPGA's own power is unused**. The budget is **seventy-four joules a day**, two AA cells over a year.

### B31 · "How do you differ from split recursions?" (S20 footer)
> **Prior splits fix the start per run or carry state; we fix it per page, for every query.** That works for one long run, not for **many short, overlapping queries**. Ours starts from **one fixed page**, with the **fewest reads**.

**전체 공통으로 막히면:** "That's in Backup N; let me open it." 하고 목록에서 연다.

## Q&A에서 자주 나올 질문 (backup 연결)

| 질문 | 장 |
|---|---|
| Why not start each page from itself? | B1 |
| Why not a longer continuous warm-up? | B2 |
| Where do L and s come from? | B4 (S07 footer) |
| How is L set? Why twenty-two? | B5 |
| What is a run? | B6 (S21 footer) |
| What about the first pages of the record? | B7 |
| What is in the state? | B8 |
| How did you choose ε, L, s, m? | B10 (ε 자체는 지환님 B21) |
| Why three slots? When do slots help? | B11 (S08, S21 footer) |
| Does a long query fit the buffer? | B15 |
| Is the buffer the same BRAM as the flash? | B16 |
| Did you measure power? | B29 |
| How do you differ from split recursions? | B31 (S20 footer) |
| What did you measure and what did you model? | B27 |
