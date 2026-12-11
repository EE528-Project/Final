# HJJ script (S19 → S21, 3:30) — 화면을 읽으며 말하는 대본

## 이 대본의 원리 (12/8 다시 맞춤)

**화면을 읽으면 대본이 된다. 외울 것은 장마다 '외울 말' 한두 개뿐이다.**

- 12/8에 **화면 글자를 대본 문장에 맞췄다.** 굵은 글씨는 화면에 그대로 있는 말이다 (숫자는 화면에 숫자로, 식은 기호로 있다). 굵지 않은 말이 외울 말이다
- 장마다 **읽는 순서** (①②③)와 **외울 말** (화면에 없는 짧은 연결 말)만 기억한다
- P · C · T 장은 왼쪽 위에 **P A C T** 칸이 있고, 지금 글자가 칠해져 있다. 그 장은 "P is for …" / "C is for …" / "T is for …"로 시작한다
- 넘기는 말은 오른쪽 아래 회색 **Next: …**에 있다
- **12/9 영어 · 발음 점검:** 화면 label만 읽던 조각 문장에 짧은 동사를 붙였다 (예: 'Warmed up from nine o'clock: one event' → '…, it finds one event'). 그래서 굵은 글씨 (화면 말) 사이의 짧은 말이 조금 늘었다. ℓ와 L, 두 k의 발음 구분은 '발음 메모'에. backup 답변 대본은 맨 아래 'Q&A: backup 답변'

- **12/9 첫 문장 규칙:** 장마다 **첫 문장은 화면 글 그대로** (제목 또는 key 줄)다. 제목에 PACT 글자를 넣었다 (S07 'P: Page-Aligned Starts', S08 'C: …', S09 · S21 'T: …'), S19 제목은 'How a Recursive Trigger Works', S06 key는 'Observed:'를 뺐다

**연습 방법**
1. 슬라이드만 띄우고 ①②③ 순서로 짚으며 화면 글을 읽는다
2. 장 시작과 끝에 '외울 말'을 붙인다
3. 세 번쯤 하면 대본 없이 된다

정진 구간은 **3:30** (본편 목표 7:45, 8분 안). 분당 약 130단어.

---

## 한눈에: 장마다 읽는 순서

```
 S19  title -> key -> three lines right of the formula -> right labels (blue, red)
 S20  key -> row 1 -> row 2 -> row 3 (red lines) -> bottom question
 S06  key -> line 4 + Request A, B -> small line (33 of 420) -> line 5 (124x)
 S02  title, key -> box 3 -> chart (8 vs 1417) -> "Now, P, C, and T"
 S07  title "P: ..." -> key -> step 1 -> step 2 -> step 3
 S08  title "C: ..." -> key -> two queries (9, 10) -> "In general" -> bottom line (64 adjacent pages: 256, 69; a single page gains nothing)
 S09  title "T: ..." -> key -> arrows (flash ... event list) -> table (142 us)
 S21  key -> top lines -> bottom line (adjacent pages) -> handoff
```

---

## S19 · Background: How a Recursive Trigger Works [0:30]

**읽는 순서:** ① 제목 → ② key 줄 → ③ 식 오른쪽 세 줄 → ④ 그래프 오른쪽 (파랑, 빨강)

> ① Now, let's start with **how a recursive trigger works**.
> ② `key` **A recursive trigger remembers the past, so where it starts matters.**
> ③ `→ three lines` **a and ell** are the **short and long averages of energy**. **The trigger fires when a is over k times ell.** The **highlighted** part is **the previous state**.
> ④ `→ right labels` Here's a real **earthquake**. **Warmed up from nine o'clock**, it finds **one event, the quake**. **Started cold at a hundred eighty seconds**, it fires **a false event first**.

**외울 말 (화면에 없음):** Now, let's start with · Here's a real earthquake. · it finds / it fires

- ②의 세 문장은 식 오른쪽 세 줄과 같은 말이다 (12/6 화면을 대본에 맞춤). 식 자체는 읽지 않는다

## S20 · Background: Two Prior Fixes [0:25]

**읽는 순서:** ① key 줄 → ② 첫째 줄 → ③ 둘째 줄 → ④ 셋째 줄 (빨간 선) → ⑤ 아래 질문

> ① `key` **Prior fixes split one long run; a float's queries don't line up with it.**
> ② `→ row 1` **Warm-up blocks: each block first warms up on the two pages before it.**
> ③ `→ row 2` **Carried state: each block starts from where the block before it ended.**
> ④ `→ row 3` **Each red line is a query: any start, overlapping, not on block edges.**
> ⑤ **So which page should each query warm up from?**

**외울 말 (화면에 없음):** (없음: 화면만 읽는다)

- 논문 이름 (Belletti, Nehab)은 말하지 않는다. 줄 이름 (Warm-up blocks, Carried state)으로 가리킨다

## S06 · Observation: The Start Matters [0:25]

**읽는 순서:** ① key 줄 → ② 위 ④ 줄과 그림 (Request A, B) → ③ ④ 줄 밑 작은 글씨 → ④ 위 ⑤ 줄

> ① `key` **The start changes answers, and restarting costs reads.**
> ② `→ line ④, Request A, B` **Two requests, same page, different events**: **Request A finds the event**, **Request B misses it**.
> ③ `→ small line` **After a lost message, the list we ask for again differs on thirty-three of four hundred twenty days.**
> ④ `→ line ⑤` A **midnight restart** gives the **same answer** with **far more reads**: **a hundred twenty-four times as many pages**.

**외울 말 (화면에 없음):** A … gives … with

## S02 · Our Answer [0:20]

**읽는 순서:** ① 제목 → key 줄 → ② 상자 3 → ③ 그래프 두 숫자 → ④ 넘김

> ① So here's **our answer**. **Fix where each page's warm-up starts: one answer per page, fewest reads.**
> ② `→ box 3` **Fewest reads, proved, built in hardware.**
> ③ `→ chart` A **fixed start** reads about **eight** pages; a **midnight restart**, about **fourteen hundred**.
> ④ Now, **P, C, and T**.

**외울 말 (화면에 없음):** So here's · Now, P, C, and T.

- 그래프 읽는 법: 점 하나 = 질의 하나 (지진 23개 × trigger 설정 12개 = 276, footer). x축 (아래 이름 "Where the warm-up starts")은 warm-up을 어디서 시작하나 (왼쪽 우리 고정 시작점, 오른쪽 자정 재시작); 점과 선의 뜻은 그래프 안 왼쪽 위 범례; 점의 좌우 흩어짐은 겹치지 않게 한 것이라 뜻이 없다. y축은 읽은 page 수, log 눈금 (한 칸 10배). 검은 줄은 중앙값 (7.5 → 8, 1417). 우리 쪽 3~35는 L (1~22) 차이, 자정 쪽 80~1907은 지진이 하루 중 언제냐의 차이
- 아래 줄의 1/124는 질의마다 비율을 낸 뒤의 중앙값이다. 화면의 두 중앙값을 나누면 약 177이라 물으면 "the median of per-query ratios"

## S07 · P: Page-Aligned Starts [0:30]

**읽는 순서:** ① 제목 → key 줄 → ② 아래 줄 1 (파란 화살표) → ③ 줄 2 (빨간 화살표) → ④ 줄 3 (query 막대)

> ① **P: page-aligned starts.** **Each page k warms up from a fixed page, c of k, the same in every query.**
> ② `→ step 1` **Go back L**, that's **four pages**, **so a cold start can fade**: **eight to four, nine to five.**
> ③ `→ step 2` **Then round down to a start**: there's **one every s**, here **two pages**. So **nine** goes **to four**, and **eight and nine share one run.**
> ④ `→ step 3` **The rule uses only k**, so **every query gives page eight the same start.**

**외울 말 (화면에 없음):** that's · there's … here · So nine goes to four, and

- 순서가 "말로 된 규칙 → 예시 → 식"이다 (12/8). 식은 읽지 않고 "that's c of k"로만 가리킨다
- s = 2는 "시작점을 2 page마다 하나"라는 뜻이다. 그래서 page마다 warm-up이 4~5 page다 (page 8은 4, page 9는 5)
- '같은 시작점'은 c(k)가 k만으로 정해지기 때문이다 (Prop. 2). s는 같은 시작점과 상관없고, 동시에 살아 있는 run 수를 줄인다 (S21)
- 물으면: L, s를 정하는 법은 footer의 Backup 4

## S08 · C: Certified Fewest Reads [0:30]

**읽는 순서:** ① 제목 → key 줄 → ② 두 질의 줄 (8~11, 9~12)과 합계 → ③ In general → ④ 아래 문장 (64 adjacent pages: 256, 69; a single page gains nothing)

> ① **C: certified fewest reads.** **A query reads one start step, one warm-up and its pages; none reads fewer.**
> ② `→ two rows` **Eight to eleven** reads **nine** pages. **Nine to twelve** must **round down** one more page **to a start**: **ten**.
> ③ `→ In general` **L and s** stay **fixed**; only the query changes. **In general**, a query **reads** at most **s plus L plus q** pages.
> ④ `→ bottom line` **On sixty-four adjacent pages, one saved state reads two hundred fifty-six, and two read sixty-nine; a single page gains nothing.**

**외울 말 (화면에 없음):** reads · only the query changes · a query reads at most

- 두 질의 모두 L = 4, s = 2다. L과 s는 trigger 설정으로 정해지고 질의마다 바뀌지 않는다. 바뀌는 것은 질의의 길이 q와 시작 위치뿐이다
- 더하는 순서와 식은 그림의 왼쪽부터 (start step s + warm-up L + asked q)다. 색도 칸 · 합계 · 식에서 같다 (s 빨강, L 남색, q 초록). 덱 전체 (S08, B1~B3, B31)가 s + L + q 순서와 이 색을 쓴다 (S07 식, B4 식, S21 그림 포함). 논문은 q + L + s로 쓰지만 같은 식이다
- s 칸 = filter history 1 page + 시작점으로 내린 몫 (0 … s − 1). run은 s page마다만 시작하므로 (그림 위 "start pages") 시작점이 아닌 page는 앞의 시작점까지 내려간다 (9 → 5 → 4, 분홍). 8~11은 내린 몫 0, 9~12는 1이라 (1+0)과 (1+1)이고, 1+1 = 2 = s가 최악이다
- s와 slot은 서로 다른 공유다. s: 한 시작점 뒤의 s page가 run 하나를 같이 쓴다 (warm-up 한 번으로 s개 답). slot: 겹쳐 사는 run들이 page 한 번 읽은 것을 같이 쓴다 (읽기 공유). run끼리 state는 나누지 않는다: 각 run은 자기 시작점에서 차갑게 시작하고, 그래서 어느 질의든 같은 답이 나온다 (B8). 물으면: "s pages share one warm-up; slots share each page read. Runs never share state."
- 빗금 page 3은 시작점이 아니다. recursion은 page 4에서 차갑게 시작하고, page 3은 16-tap filter를 채울 마지막 15 sample만 준다 (state를 가져오는 것이 아니다). 물으면: "Page three only fills the filter; the recursion itself starts cold on page four."
- 그래프는 다른 설정 (인접한 64 page, L = 3, footer)이다. slot은 인접한 page를 물을 때만 읽기를 줄인다: page 하나나 흩어진 page는 page마다 run이 따로라 slot이 몇 개든 같다 (B10; board lookup은 1~2 page). 그래서 ④에서 'adjacent'를 먼저, 'a single page gains nothing'을 끝에 말한다

## S09 · T: Triggers in Hardware [0:25]

**읽는 순서:** ① 제목 → key 줄 → ② 화살표 따라 (Flash → … → Event list) → ③ 표 첫 줄

> ① **T: triggers in hardware.** **A datapath beside the flash runs the trigger; firmware sets each start.**
> ② `→ follow the arrows` **Pages** go from the **flash** into the **page buffer**, then through the **averages**, the **filter and recursion**, and the **saved states**. Out comes the **event list**, sent **to the link**.
> ③ `→ table` Each page takes **a hundred forty-two microseconds**.

**외울 말 (화면에 없음):** go from … into …, then through · Out comes …, sent · Each page takes

## S21 · T: Slots Keep the Runs [0:25]

**읽는 순서:** ① key 줄 → ② 그림 위 두 줄 → ③ 아래 줄 → ④ 넘김

> ① `key` **Each slot keeps one run across pages; firmware loads it only when a run starts.**
> ② `→ top lines` **Each run lives** for **six pages**, and **a new one starts every two pages**, so we need **three slots**.
> ③ `→ bottom line` **Slots help only on adjacent pages, where runs overlap; scattered pages gain nothing.**
> ④ Now, Jeehwan will show our board results. (천천히, 힘주어)

**외울 말 (화면에 없음):** lives for · so we need · Now, Jeehwan will show our board results.

- run = 시작 page에서 상태를 만들어 page를 넘어가며 이어 가는 trigger 계산 한 줄기 (B6, S21 footer 링크)
- m = 3인 이유: run 하나가 L + s = 6 page 살고, 2 page마다 새 run이 시작하니 6 / 2 = 3개가 동시에 산다. 반대로 m이 정해지면 s는 그보다 작게 할 수 없다 (s = ⌈L/(m−1)⌉, B4)
- 색: warm-up (L) 남색, 답하는 구간 (s) 빨강, S07 · S08과 같다
- 표 숫자 (LUT, 7 % 등)는 화면에 두고 말하지 않는다
- 아래 줄 "Slots help only on adjacent pages, where runs overlap; scattered pages gain nothing."은 그대로 읽는다 (화면 원문). slot 하나에 run 하나: run이 겹칠 때 (요청 page들이 L + s 안으로 붙어 있을 때)만 한 번 읽은 page를 나눠 쓴다. 흩어진 page는 page마다 run이 따로라 slot 수와 무관하다 (B10 표). 3개를 쓴 이유: 기본 L = 22에서 거슬러 가는 양이 22 → 11 page (LUT +429), 4개는 11 → 8로 3 page만 더 준다. scan이 얼마나 자주 오는지는 가정 (request log 없음; 알려진 float 요청은 약 5 page). footer의 Backup 10로 간다

---

## 외울 말 모음 (이것만 외운다)

| 장 | 외울 말 |
|---|---|
| S19 | Now, let's start with · Here's a real earthquake. · it finds / it fires |
| S20 | (없음: 화면만 읽는다) |
| S06 | A … gives … with |
| S02 | So here's · Now, P, C, and T. |
| S07 | that's · there's … here · So nine goes to four, and |
| S08 | reads · only the query changes · a query reads at most |
| S09 | go from … into …, then through · Out comes …, sent · Each page takes |
| S21 | lives for · so we need · Now, Jeehwan will show our board results. |

---

## 시간이 밀릴 때 (실전용)

시각은 모두 **발표 시작 (표지)부터** 잰다. 지환님 앞 구간은 2:05에 끝난다.
- S06이 끝났을 때 계획은 **3:25**다. **3:35를 넘었으면** S02는 ①과 ④만 말하고 "Now, P, C, and T"로 넘긴다
- S09가 끝났을 때 계획은 **5:10**이다. **5:20을 넘었으면** S21은 ①, ③, ④만 말한다 (②를 건너뜀)
- 정진 구간이 끝나는 목표는 **5:35**다 (앞 구간 2:05 + 정진 3:30)

---

## 발음 메모

**숫자 읽는 법 (화면 값 그대로)**

| 화면 | 읽기 |
|---|---|
| 09:00 | nine o'clock |
| 180 s | a hundred eighty seconds |
| 33 of 420 | thirty-three of four hundred twenty |
| 124× | a hundred twenty-four times |
| 8 / 1417 | about eight / about fourteen hundred |
| 64 adjacent pages | sixty-four adjacent pages (ad-JAY-sent) |
| 256 / 69 | two hundred fifty-six / sixty-nine |
| 142 µs | a hundred forty-two microseconds |
| 7 % | seven percent |

**강세 (굵은 부분을 세게)**
- re-**CUR**-sive
- **DAY**-ta-path
- **MY**-cro-sec-onds
- **FIRM**-ware
- **AV**-er-a-ges
- ad-**JA**-cent, over-**LAP** (동사), **SCAT**-tered

**헷갈리기 쉬운 발음**
- **ℓ (긴 평균)과 L (warm-up 길이)은 둘 다 "ell"이다.** S19에서는 "a and ell, the short and long averages"처럼 평균이라는 말을 붙이고, S07부터는 L을 처음 말할 때 "warm-up L"처럼 붙인다. 질문에서 헷갈리면 "lowercase ell is the long average; capital L is the warm-up"
- **k도 두 개다:** S19의 k (문턱, "k times ell")와 S07의 k (page 번호). S07에서는 "page k"라고 말한다
- **MCU**는 "M-C-U"라고 글자로 읽는다. **µs**는 "microseconds"
- "**a hundred twenty-four times as many pages**": 길어서 숨이 찬다. "a hundred twenty-four times" 다음에 쉬고 "as many pages"
- "**certified**" = **SER**-ti-fied, "**page-aligned**" = page-a-**LIGNED** (g 소리 없음)

**논문 이름은 말하지 않는다**
- S20에서 선행 논문은 줄 이름 (Warm-up blocks, Carried state)으로 가리킨다. 저자와 연도는 줄 이름 밑 작은 글씨에 있다
- 질문에서 이름을 물으면 "It's on the slide" 하고 가리키거나, Backup 29로 넘긴다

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

## Q&A: backup 답변 (정진 담당)

**쓰는 법:** 질문이 오면 B0 (backup 목록)에서 그 장을 누르거나 (발표 화면 PDF에서 링크), 본편 footer의 Backup 링크를 누른다. 장을 띄운 뒤 아래 두세 문장을 말하고, 나머지는 화면을 가리킨다. 굵은 글씨는 그 장 화면에 있는 말이다. 지환님 담당 backup (B19~B13, B16, B17, B12, B18, B30) 질문이면 "Jeehwan will take this one."

### B1 · "Why not start each page from itself?"
> **A recursive trigger then loses its warm-up and its events.** On the earthquake from S19, a **page-local start** fires **a false event first**; a warm-up start finds **the quake only**. The reason is that **an event on the page raises the page's own start scale**, so its threshold rises. It does read fewer pages, just **q**, so we keep it as an option where it has been checked.

### B2 · "Why not a longer continuous warm-up?"
> A continuous warm-up **depends on where the query starts**. After a lost message, the **joined lists differ** on **thirty-three of four hundred twenty days**; with the fixed start, **zero**. A longer warm-up **shrinks the start error but not to zero**, so **events near the threshold** still flip. A **midnight restart** also gives zero, but reads **a hundred twenty-four times** the pages.

### B3 · "Why not store every setting's state?"
> **A checkpoint grid costs forty-eight bytes per page for each setting**, written on every page. It is **exact only on its grid**: no other band, detector or time constant. And it **pays off only above about a hundred to three hundred lookups a day**. The fixed start **stores nothing**, and the setting can be **chosen later**.

### B4 · "Where do L and s come from?" (S07 footer)
> **L** is the number of pages for **a cold start to fade below epsilon**. The error shrinks a little every sample, so L is the time constant over the page size, times log of one over epsilon. **At the default epsilon, L is twenty-two pages.** **s** is the **smallest step m slots allow**, L over m minus one, rounded up, so **no slot is reused while its run still answers.**

### B6 · "What do you mean by a run?" (S21 footer)
> **A run is one pass of the trigger from a start page forward**, keeping its state in one slot. The run started at **page four** warms up on **pages four to seven** and answers **pages eight and nine**. So pages eight and nine **share one run**: it's computed once, and it's **the same in every query**.

### B8 · "What do s, L, q and m do?" / "Why do slots make it faster?" (S08 footer)
> **Only q comes from the query; s, L and m are fixed in the design.** **A slot keeps one run's state, so each page is read once and fed to every live run.** With **one slot**, every page warms up again: **two hundred fifty-six reads**; with **three slots**, **sixty-eight**. And **s sets how many slots**: a **bigger s** means **fewer runs alive at once**, so **fewer slots**, but a few **more reads**.

### B10 · "When does your design help?" / "Why three slots?" / "Can one slot do it?" / "Are scans common?"
> **Every query gets the same answers; slots cut reads only for adjacent pages.** **A slot holds one run, and runs share reads only where they overlap.** **Scattered pages need a run each**, so the number of slots doesn't matter: one page reads four to six pages either way. For **sixty-four adjacent pages**, one slot re-reads them for every run, **256**; **two slots read each page once, 69**. **We took three because at L of twenty-two that halves the round-down, twenty-two pages to eleven, for 429 LUTs; a fourth saves only three more.** (scan이 많냐고 물으면) **We have no request logs. The float requests we know of are about five adjacent pages; long scans are the re-query case, which we assume rather than observe.**

### B22 · "What exactly does bit-exact mean?"
> **The board's event list equals the PC model's, bit for bit, in every request.** We compare **every event: its page, its sample and its value**; **one extra event, or one sample off, fails.** It's possible because **all arithmetic is fixed point**, so equal inputs give equal bits. It shows the board computes the model; agreement with streaming is **J**, on S11.

### B23 · "How general is it?" / "Does it work on other signals?"
> **The guarantees hold for any signal**: one answer per page and the read bound come from **proofs that use no signal values**. **Accuracy was checked on float-like signals**: **sea-floor pressure and moored hydrophones**, below twenty hertz. **Not tested: a float's own record**, a deployed float, real NAND or Iridium. Other nodes keep the guarantees, but **their accuracy needs their own data**.

### B14 · "What is inside the datapath?"
> **A page is read once into a four-kilobyte buffer.** Two passes **replay it for statistics**, and a third runs **the filter and the recursion on three state slots**, in fixed point. In the SoC it uses **fifty-five hundred LUTs**, and it was **bit-exact in all two hundred eighty-four board runs**. The table shows each extra slot adds a few hundred LUTs.

### B15 · "What does the firmware do?"
> **For each page, it takes the start, c of k, and the slot of that run.** It **loads a start state only when a run begins**; otherwise **the slot keeps its state**. Then it **collects the events** for the answer message. Running the trigger in firmware instead would cost **one point four millijoules a lookup**.

### B25 · "What did you measure, and what did you model?"
> **Answers and reads are measured on the board.** **Energy and the link are modelled**: flash energy from datasheets, the datapath from the post-layout chip. The table says which is which, row by row.

### B29 · "How do you differ from split recursions?" (S20 footer)
> **Prior splits fix the start per run, or carry state from the block before.** That works for one long run, not for **many short, overlapping queries**. **We fix the start per page**, so it's the same in every query, and we **prove the reads are the fewest**.

**전체 공통으로 막히면:** "That's in Backup N; let me open it." 하고 B0에서 연다.

## Q&A에서 자주 나올 질문 (backup 연결)

- "Why not start each page from itself?" → B1
- "Why not a longer continuous warm-up?" → B2
- "Where do L and s come from?" → B4 (S07 footer)
- "How is ε chosen?" → B19
- "How do you differ from prior split recursions?" → B29 (S20 footer 링크)
- "What did you measure and what did you model?" → B25
