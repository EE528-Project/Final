# LJH script (S01, S03 → S18, S10 → S14, 4:15) — 화면을 보며 말하는 대본

## 이 대본의 원리 (12/11 개정: 읽지 말고 말하기)

**화면을 보면서 말하되, 화면을 읽지는 않는다.**

- **굵은 글씨는 화면에 있는 단어다.** 눈으로 그 단어를 찾아 짚으면서, 문장은 말하듯 잇는다. 청중은 화면을 읽고, 발표자는 그 단어를 넣어 설명한다
- 장마다 흐름은 같다: **질문이나 연결 한마디 → 핵심 → 근거 숫자 하나 → 다음 장으로 이어지는 말.** 앞 장의 끝이 다음 장의 질문이 되게 썼다 (아래 '이야기 줄기')
- 문장은 짧게, 한 문장에 생각 하나, 숫자도 한 문장에 하나. `/`는 숨 쉬는 곳이다
- S10 · S12는 왼쪽 위 **P A C T** 칸의 글자 (T, A)로 시작한다. 정진 구간 (P, C, T)과 이어진다
- 꼭 할 말 (Must)과 넘김 문장은 `LJH_script_spec.md`를 따른다. 화면이 바뀐 곳은 화면에 맞췄다
  - S03: 'whale calls'가 아니라 **'ocean sound'** (float가 20 Hz 위를 거른다, Backup 13)
  - S14: 펀치라인은 화면 key 줄 (S02 key와 같은 문장)
  - backup 번호는 12/11 재정리 (Method · Parts · Evidence · Cost · Prior work)를 따른다 (S03 'etc.' → **Backup 13**, 선행연구 표 → **Backup 30**)
- **장 이름 (S03 등)과 화면 번호는 다르다.** 화면 왼쪽 아래에 `<2>`처럼 화면 번호가 나온다. 제목 줄의 '화면 n'이 그 번호다. 오른쪽 위 작은 숫자 (0:30 등)는 그 장의 시간이다

| 장 | S01 | S03 | S05 | S04 | S18 | 정진 (S19 ~ S21) | S10 | S11 | S12 | S13 | S14 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 화면 | 1 | 2 | 3 | 4 | 5 | 6 ~ 13 | 14 | 15 | 16 | 17 | 18 |

- **오른쪽 아래 회색 'Next: …' 줄이 다음 장 첫마디의 단서다.** 장을 넘기기 전에 눈으로 한 번 보고, 다음 장을 그 말로 연다 (예: S04의 'Next: prior work →' → S18 "Prior work already covers …")

**연습 방법**
1. PDF (`submit/final_16.pdf`)를 전체 화면으로 띄우고, 장마다 '이 장이 하는 일'을 먼저 한 번 소리 내어 말한다
2. 대본을 보며 두 번 말한다. 굵은 단어를 화면에서 손으로 짚는다
3. 대본을 덮고 굵은 단어만 보며 말한다. 문장이 조금 달라져도 된다. 굵은 단어와 숫자만 맞으면 된다
4. 장마다 stopwatch로 잰다 (아래 시간표)

지환님 구간은 **앞 2:05 + 뒤 2:10 = 4:15** (표지 0:15 포함, 본편 목표 7:45). 분당 약 130단어로 썼다.

---

## 이야기 줄기 (이것만 기억해도 흐름이 선다)

```
 S01  who we are, what PACT stands for
 S03  a float records much more than it can send      -> "so how does it decide?"
 S05  two stages: a general trigger on the float,
      the detail on shore                               -> "what if we re-run stage 1?"
 S04  a re-run must do five things                      -> "which ones are already solved?"
 S18  prior work covers 1-3; 4 and 5 stay open          -> handoff to Jeongjin
      [Jeongjin: why, and our design: P, C, T]
 S10  T: the board gives the exact same answers         -> "but the same events as streaming?"
 S11  yes: same events, same picks                      -> "and if a message is lost?"
 S12  A: joined answers match only with the fixed start -> "what does this buy a float?"
 S13  known reads, small energy, no query state         -> conclusion
 S14  punchline, PACT once more, demo video
```

---

## 앞 구간 (0:00 → 2:05)

## S01 · 화면 1 · Title [0:15]

**이 장이 하는 일:** 우리가 누구고, PACT가 무엇의 약자인지

> Good morning. We're **Team 16**, **Jeehwan** and **Jeongjin**. /
> Our project is **PACT**: **one answer per page, from the fewest flash reads.** /
> `→ bottom line` The letters stand for **page-aligned starts**, **answers repeat**, **certified fewest reads**, / and **triggers in hardware**.

**외울 연결 말:** Good morning. We're · Our project is · The letters stand for

- 네 구는 표지 맨 아래 줄에 있다. 구마다 살짝 끊고, 마지막 'triggers in hardware' 앞에서 한 박자 쉰다

## S03 · 화면 2 · A Float Keeps What It Cannot Send [0:30]

**이 장이 하는 일:** float는 기록한 것의 대부분을 보내지 못한다 (문제)

> `→ picture` This **MERMAID float** drifts at sea / and records **earthquakes** and **ocean sound** in flash.
> `→ key` It **recorded two hundred thirteen earthquakes**, / but **sent** only **ten**. **The rest stayed in flash.**
> `→ bottom line` Why? / Each time it surfaces, the **satellite link** carries **a few hundred bytes**. An **event list fits**; **raw data doesn't**.
> `→ table` And this is real: **about a hundred floats since twenty eighteen**, with **public** data.

**외울 연결 말:** It … but sent only ten · Why? Each time it surfaces · And this is real

- 'ten'에 힘을 준다. 213 다음에 짧게 쉬면 대비가 산다
- 'etc.'를 누르면 Backup 13 (What else does a float hear?)로 간다. 발표 중에는 누르지 않는다

## S05 · 화면 3 · PACT: The System in Two Stages [0:30]

**이 장이 하는 일:** 시스템을 두 단계로 나누어 보여 주고, 부품 번호 ①~⑥을 한 번 짚는다

> So how does a float decide what to send? / **In two stages.**
> `→ box` **On the float**, parts **one to four**, the **hydrophone**, **flash log**, **datapath** and **firmware**, / run **one general trigger**.
> `→ right` **On shore**, through parts **five** and **six**, / stage 2 does **the detail**: it **classifies** events and **matches floats**.
> `→ bottom line` A **query** is just **an interval and a trigger setting**; / the **answer**, **the event list**.

**외울 연결 말:** So how does a float decide what to send? · run · through parts five and six · A query is just

- 부품을 말할 때 그림의 상자를 차례로 손으로 짚는다. 이후 장 오른쪽 아래 작은 그림이 이 번호를 쓴다
- 'classifies, matches floats'는 footer에 있다

## S04 · 화면 4 · What a Re-run Must Do [0:25]

**이 장이 하는 일:** stage 1을 새 설정으로 다시 돌릴 때의 요구 다섯 가지

> What if we **re-run** stage 1 on the stored data? / It **must do five things**.
> `→ rows` **One**, **new settings**. **Two**, **fit the link**. **Three**, find the **same events as streaming**. / **Four**, **one answer per page**. **Five**, the **fewest reads**.
> `→ bottom line` Energy is not the limit: / even a **full-day scan** costs **at most about two percent** of a **seventy-four joule** day.

**외울 연결 말:** What if we re-run stage 1 on the stored data? · Energy is not the limit

- 번호를 또박또박 말하며 줄을 짚는다. 다음 장 (S18)과 정진 구간이 같은 번호를 쓴다
- 오른쪽 service level 칸과 'Where:' 줄은 말하지 않는다. 물으면 화면 그대로

## S18 · 화면 5 · What Prior Work Covers [0:25]

**이 장이 하는 일:** 다섯 중 셋은 이미 풀렸고, 넷째와 다섯째가 남았다 → 정진님에게 넘김

> `→ grey rows` **Prior work** already covers **the first three**.
> `→ blue rows` But **four** and **five** are harder. / A **recursive trigger keeps state across pages**, so a page's answer depends on where you start. / And **split recursions run on servers**.
> **So two needs are still open. Jeongjin will show why, starting from how a recursive trigger works.** (천천히, 정진님을 보며)

**외울 연결 말:** already covers · But four and five are harder · so a page's answer depends on where you start · (넘김 문장 전체)

- 넘김 문장은 정해진 문장이다. 그대로 말한다. 정진님은 "First, how a recursive trigger works."로 받는다 (12/11 HJJ 대본). 같은 말이 두 번 이어지므로 내 문장 끝의 'how a recursive trigger works'는 정진님 쪽을 보며 넘겨주듯 말한다
- 논문 이름은 말하지 않는다. 물으면 footer의 **Backup 30**

---

## [정진 구간: S19 → S21, 화면 6 ~ 13, 2:05 → 5:35]

정진님 끝 문장: "Now, Jeehwan will show our board results." 이 말을 듣고 S10을 시작한다.

- 정진님 대본 (12/11)은 약 510단어라 3:30보다 길 수 있다 (분당 140단어로 약 3:39). **S10을 5:45쯤 시작할 수 있다.** 그래도 뒤 구간은 그대로 말하고, 아래 '시간이 밀릴 때' 규칙 (S13 7:05, S14 7:25)만 지킨다

---

## 뒤 구간 (5:35 → 7:45)

## S10 · 화면 14 · Board: Bit for Bit [0:25]

**이 장이 하는 일:** T (hardware)가 실제 board에서 PC model과 똑같은 답을 낸다

> `→ T` **T**, triggers in hardware, / **on the board**.
> `→ picture` The laptop sends a lookup, / and we check the board's events against the **PC model**.
> `→ key, bottom line` On **sea-floor pressure** data, **all four hundred sixty requests** matched **bit for bit**, / and the median read was **six to eleven pages**, **within the bound**.
> You'll see it running at the end.

**외울 연결 말:** triggers in hardware, on the board · The laptop sends a lookup, and we check the board's events against · You'll see it running at the end.

- 'within the bound'는 정진님 S08의 식 (s + L + q)이다. 'read bound'라고 하지 않는다
- 오른쪽 표 (23 lookups, 12 stations, 10 settings)는 말하지 않는다

## S11 · 화면 15 · Same Events as Streaming [0:25]

**이 장이 하는 일:** board가 맞는 것과 별개로, 고정 시작이 streaming과 같은 event를 찾는가

> But does the **fixed start** find **the same events as streaming**?
> `→ graph` Agreement of one means identical. / In **blue**, the setting we use, the median is at least **point nine nine nine two**, / on **all four deployments** and **both hydrophones**.
> `→ right` **Distant quakes** get **the same pick**: / **ninety-nine point eight percent** on the sea floor, **all** on hydrophones.

**외울 연결 말:** But does … · Agreement of one means identical. · the setting we use

- 파랑은 ε 0.005 (adopted)다. 물으면 "epsilon point zero zero five", 고른 방법은 Backup 21
- 판정 규칙을 먼저 정한 것 ('Rules set before each run')은 시간이 남을 때만: "And we set the rules before each run." 물으면 Backup 26
- 그래프 읽는 법 (점은 설정들의 중앙값, 막대는 가장 낮은 값까지)은 그래프 밑 작은 글씨에 있다. 물으면 그대로
- 첫 21일 hydrophone은 P파가 9개뿐이라 pick 판정을 하지 않았다. 382 P, 62 P는 말하지 않는다

## S12 · 화면 16 · One Answer per Page [0:25]

**이 장이 하는 일:** A (answers repeat): 잃은 message를 다시 물어 합쳐도 같은 답이 나오는 것은 고정 시작뿐

> `→ A` **A**, answers repeat. / Here's why it matters on a float.
> `→ left rows` Replies over satellite **get lost**. / We **ask again** for the missing pages and **join** them to the **first reply**. / **Is the joined list the one-query list?**
> `→ chart, bottom line` If the **warm-up** starts at **the request**, **thirty-three of four hundred twenty days differ**. / With the **fixed start**, **zero**.

**외울 연결 말:** Here's why it matters on a float. · Replies over satellite get lost. · If the warm-up starts at the request … With the fixed start, zero.

- 'zero'는 천천히, 힘주어. 이 장의 결론이다
- 33 of 420은 정진님이 S06에서 한 번 말했다. 여기서는 '고정 시작은 0'과 나란히 들려준다

## S13 · 화면 17 · What It Buys a Float [0:20]

**이 장이 하는 일:** 고정 시작이 float에 주는 것 세 가지

> `→ box 1` **Reads are known before each query**: / a lookup reads a median of **six to eleven pages**.
> `→ box 2` So even a **full-day scan** takes / **at most about two percent** of a **seventy-four joule** day.
> `→ box 3` And **no query state** stays **on the float**; / a lost message is **asked again**.

**외울 연결 말:** So even … takes · And … stays on the float

- **S13을 7:05 넘어서 시작하면 첫 줄만 말하고 S14로 간다**
- 셋째 줄은 S12와 이어진다. 'asked again'에서 S12를 떠올리게 한다

## S14 · 화면 18 · Conclusion + demo [0:35, 영상 14초 포함]

**이 장이 하는 일:** 펀치라인, PACT 네 글자를 한 번 더, 그리고 영상으로 끝

> To wrap up: / **fix where each page's warm-up starts: one answer per page, fewest reads.**
> `→ table` That's PACT: / **page-aligned starts**, **answers** that **repeat**, **certified fewest reads**, / and **triggers in hardware**.
> Here it is running on the board. `click ▶ Demo`
> `over the video` A lookup goes to the board … / the events come back … / bit-exact, and the same answer on the shared page.
> Thank you.

**외울 연결 말:** To wrap up · That's PACT · Here it is running on the board. · (영상 위 세 토막) · Thank you.

- 첫 문장은 정진님 S02 key와 같은 문장이다. 처음과 끝이 같아서 펀치라인이 남는다. 천천히, 힘주어
- 시간이 남을 때만, 영상 전에: "**Next**: **real NAND flash**, **a satellite modem**, and **a float's own record**."
- 영상 위 말은 장면에 맞춰 세 토막으로 끊는다 (요청 → 답 → BIT-EXACT YES / SAME ANSWER YES)
- **S14를 7:25 넘어서 시작하면** 영상은 건너뛰고 첫 두 줄과 "Thank you."로 끝낸다
- **링크가 안 열리면:** "The picture on the board slide shows the same run: bit-exact, and the same answer on the shared page. Thank you."

---

## 외울 연결 말 모음 (이것만 외운다)

| 장 | 외울 연결 말 |
|---|---|
| S01 | Good morning. We're · Our project is · The letters stand for |
| S03 | It … but sent only ten · Why? Each time it surfaces · And this is real |
| S05 | So how does a float decide what to send? · run · through parts five and six · A query is just |
| S04 | What if we re-run stage 1 on the stored data? · Energy is not the limit |
| S18 | already covers · But four and five are harder · so a page's answer depends on where you start · **So two needs are still open. Jeongjin will show why, starting from how a recursive trigger works.** |
| S10 | triggers in hardware, on the board · The laptop sends a lookup, and we check the board's events against · You'll see it running at the end. |
| S11 | But does … · Agreement of one means identical. · the setting we use |
| S12 | Here's why it matters on a float. · Replies over satellite get lost. · If the warm-up starts at the request … With the fixed start, zero. |
| S13 | So even … takes · And … stays on the float |
| S14 | To wrap up · That's PACT · Here it is running on the board. · Thank you. |

---

## 시간표와 시간이 밀릴 때 (실전용)

시각은 모두 **발표 시작 (표지)부터** 잰다.

| 장 | 길이 | 끝나는 시각 | 단어 수 (분당 130이면) |
|---|---|---|---|
| S01 | 0:15 | 0:15 | 36 (17 s) |
| S03 | 0:30 | 0:45 | 63 (29 s) |
| S05 | 0:30 | 1:15 | 63 (29 s) |
| S04 | 0:25 | 1:40 | 58 (27 s) |
| S18 | 0:25 | **2:05** | 52 (24 s) |
| 정진 | 3:30 | **5:35** | |
| S10 | 0:25 | 6:00 | 54 (25 s) |
| S11 | 0:25 | 6:25 | 56 (26 s) |
| S12 | 0:25 | 6:50 | 55 (25 s) |
| S13 | 0:20 | 7:10 | 46 (21 s) |
| S14 | 0:35 | **7:45** | 57, 영상 위 19 포함 (말 약 18 s + 영상 14 s = 32 s) |

- 단어 수는 `>` 줄의 말만 센 것이다. 합계는 앞 구간 약 2:06, 뒤 구간 약 2:09다. S14는 영상 위 말과 "Thank you."를 포함하고, 영상 14초가 따로 든다
- **S04가 끝났을 때 1:50을 넘었으면** S18 둘째 줄의 'so a page's answer depends on where you start'를 뺀다
- **S13을 7:05 넘어서 시작하면** S13은 첫 줄만 말한다
- **S14를 7:25 넘어서 시작하면** 영상은 건너뛰고 결론과 "Thank you."로 끝낸다
- S14는 반드시 **8:00 전에** 끝낸다 (8분을 넘긴 내용은 평가하지 않는다)

---

## 자연스럽게 들리게 하는 요령

- **질문은 질문처럼 올려 말한다:** "So how does a float decide what to send?" / "But does the fixed start find the same events as streaming?" 질문 뒤에 반 박자 쉬고 답한다
- **대비는 두 토막으로:** "recorded two hundred thirteen / but sent only ten", "thirty-three of four hundred twenty days differ / with the fixed start, zero". 뒤 토막에 힘을 준다
- **숫자 앞에서 반 박자 쉰다.** 숫자는 화면에 있으니, 말할 때 손으로 그 숫자를 짚는다
- **화면을 보는 시간과 청중을 보는 시간을 나눈다:** 굵은 단어를 찾을 때만 화면을 보고, 문장 끝은 청중을 보며 말한다
- **문장이 조금 달라져도 괜찮다.** 지켜야 할 것은 굵은 단어, 숫자, 넘김 문장, 펀치라인뿐이다

---

## 발음 메모

**숫자 읽는 법 (화면 값 그대로)**

| 화면 | 읽기 |
|---|---|
| 10 of the 213 | ten / two hundred thirteen |
| since 2018 | since twenty eighteen |
| 74 J | seventy-four joules |
| 2 % | two percent |
| 460 | four hundred sixty |
| 6~11 | six to eleven |
| ε 0.005 | epsilon point zero zero five |
| 0.9992 | point nine nine nine two |
| 99.8 % | ninety-nine point eight percent |
| 33 of 420 | thirty-three of four hundred twenty |
| 1.4 mJ (Backup 28) | one point four millijoules |
| 1,688 (Backup 28, 12) | sixteen eighty-eight |

**강세 (굵은 부분을 세게)**
- **MER**-maid
- **HY**-dro-phone
- **EP**-si-lon
- **DAY**-ta-path
- **FIRM**-ware
- **SAT**-el-lite
- **SER**-ti-fied

**헷갈리기 쉬운 말**
- **'fixed start'는 조회의 시작이 고정된다는 뜻이 아니다.** 고정되는 것은 page k의 warm-up이 시작하는 page c(k)다. 물으면 "Each page warms up from a page fixed by its number, the same in every query."
- **'fixed trigger' (Backup 23)와 'fixed start'는 다르다.** fixed trigger는 지금 float에 고정된 stage 1 trigger다
- **PC model**은 "P-C model", **NAND**는 "nand", **sky130**은 "sky one-thirty", **µJ**는 "microjoules"
- **PKIKP** (Backup 13)는 글자로 "P-K-I-K-P", **NRS02**는 "N-R-S oh-two"
- **Hunga Tonga**는 "HOONG-ah TONG-ah"

**말하지 않는 것**
- 'first', 'novel', 'new here'
- 내부 표기: S1 / S2 / R, 실험 번호 (X150 등), 'stitched', 'station-day', 'host model', 'read bound'
- 화면에 없는 숫자

---

## Q&A: backup 답변 (지환 담당)

**쓰는 법:** 질문이 오면 backup 목록 (화면 19 · 20, Backup 1/2 · 2/2)에서 그 장을 누르거나, 본편 footer의 Backup 링크를 누른다. 목록 1/2와 2/2는 'Other list'로 오간다. 장을 띄운 뒤 아래 두세 문장을 말하고, 나머지는 화면을 가리킨다. 굵은 글씨는 그 장 화면에 있는 말이다. 다 말하면 장 오른쪽 위 **← Backup list**로 목록에 돌아간다.

- **지환 담당:** B12 ~ B14, B18 ~ B23, B26, B28, B30, B32
- **정진 담당:** B1 ~ B11, B15 ~ B17, B24, B25, B27, B29, B31. 이 장들의 질문이면 "Jeongjin will take this one."
- **숫자만 물으면:** 목록의 **B33 Key numbers** (B33 · B34). 숫자 옆 장 번호를 누르면 그 장이 열린다

**답의 모양:** 첫 문장은 화면 key 줄로 바로 답하고 ("Short answer: …"), 둘째 문장에서 근거 숫자 하나, 셋째 문장에서 한계나 이유 하나.

### B21 · "How is ε chosen?" / "Is 0.99 significant?"
> Short answer: **epsilon point zero zero five was set on one sample**, and **on three new windows, all intervals exceed point nine nine nine.** **Smaller epsilon means a longer warm-up.** And **these windows were not used to set epsilon**. **At point zero five, the intervals reach below point nine nine.**

### B22 · "What about the vertical seismometers?"
> **They agree too, but they are a proxy: the float records pressure, not ground motion.** On **twelve stations**, agreement is **point nine nine two pooled**, every station **at least point nine seven nine**. One honest miss: **on pressure channels, the byte test was not supported**; **with a median of two visible quakes per station, one event moves the bytes a lot.**

- byte test = recall 0.95에 필요한 byte가 streaming의 5 % 안에 드는가 (SNR ≥ 5인 지진 기준, footer)

### B23 · "Does re-running raise recall?"
> Yes. **Keeping the record raises recall; the fixed start keeps those answers exact.** On **Cascadia**, the **fixed trigger** found **thirteen of forty-five** quakes; **lookups in the record** found **forty-two**. So **the gain comes from keeping the record**, and **the fixed start makes those answers repeat.**

- 'Fixed trigger' = float에 고정된 지금의 stage 1 trigger. 'fixed start'와 다르다
- Lookup = 목록에 있는 지진마다 P 도착 주변 page에서 pick 하나 (화면 둘째 줄)

### B26 · "Were the tests chosen after the fact?"
> **No: each rule was committed before its data, and failed tests are reported too.** **A rule is the data, method, metric and pass mark, committed before download or scoring.** For example, **the joined-list** rule was fixed **the evening before** its result. And **the byte test on pressure was not supported**; it's in the table.

### B28 · "How much energy does a lookup cost?"
> **A one-page lookup costs under one millijoule**: **point five nine** for flash, **point two two** for the datapath. **A full-day scan costs at most about two percent of seventy-four joules**, **a twenty-seven kilojoule battery over a year**. **In firmware instead, the trigger part costs one point four millijoules.**

### B20 · "What does stage 1 target, on what data?"
> **Distant and local earthquakes, on sea-floor pressure and moored hydrophones.** That's **twenty pressure stations** in **Cascadia, Gorda and Alaska**, and **two hydrophone sites**. We didn't use the float's own data because **MERMAID's continuous record is not public: its archive keeps only what floats sent.**

### B30 · "How does each prior scheme compare?" (S18 footer)
> **Each line of work meets some needs; four with five, for a recursion, is left.** **Read-path filters** give one answer per page and few reads, but only when they keep no state. **Split recursions** give the same events, but **no** bound on reads. A recursive trigger needs both.

### B32 · "Do deployed systems already work in two stages?"
> **Yes: they detect on the node and decide on shore.** A **MERMAID float detects and screens P waves; a person checks each record**, and **whale buoys** and **volcano networks** work the same way. The catch: **stage 1 settings can be tuned by satellite, but its algorithm is fixed before deployment.** We keep the two stages and let stage 1 re-run on the stored record.

### B12 · "What does the hydrophone record?" (part ①)
> **One hydrophone at about forty hertz, a year of it kept in flash**: **sixteen eighty-eight pages a day**. **Its band ends at twenty hertz.** We test on **sea-floor pressure**, **the float's kind of sensor**, and **moored hydrophones**, **open water, like a float**.

### B13 · "What else does a float hear?" (S03 'etc.')
> **Below twenty hertz: earthquakes, eruptions, ships and ocean noise.** **Distant quakes** give **mantle images**, **T-phases** show **events at sea**, and many floats recorded the **Hunga Tonga** eruption in twenty twenty-two. Whale calls mostly don't make it: **its filter removes sound above twenty hertz.**

### B14 · "How are pages laid out in flash?" (part ②)
> **Fixed-size pages in time order, one stream per page.** **Each page is four kilobytes: two thousand forty-eight samples of sixteen bits**, and **a spare area keeps the stream, sequence number, time and rate.** **So a page number fixes its time, and the page its warm-up starts from.**

### B18 · "What fits in a message?" (part ⑤)
> **An event list fits; raw data does not.** **Answers go in three-hundred-forty-byte messages: eight bytes per event and a twenty-byte trailer.** But **a raw window of plus or minus sixty seconds** is **twelve kilobytes per event**: it fits **neither** link.

### B19 · "What does a shore query carry?" (part ⑥)
> **A stream, an interval and a trigger setting, in one short message.** **The request is twelve bytes; a new sixteen-tap filter adds thirty-two: about fifty bytes.** And **a lost answer message is asked again by its pages; the float keeps no query state.**

- footer의 Q15 = 16-bit fixed-point 형식 이름 ("Q fifteen")

**막히면:** "That's in Backup N; let me open it." 하고 backup 목록에서 연다.

## Q&A에서 자주 나올 질문 (backup 연결)

- "Is 0.99 good enough?" / "How did you pick ε?" → Backup 21 (ε, L, s, m을 함께 물으면 Backup 10, 정진님)
- "Why not use the MERMAID data itself?" → Backup 20, 12
- "Does this improve detection?" → Backup 23
- "Did you tune the tests to pass?" → Backup 26
- "What does it cost in energy?" → Backup 28
- "Doesn't prior work already do this?" → Backup 30 (S18 footer), 32 (현장의 두 단계 시스템)
- "How do you differ from split recursions?" → Backup 31 (정진님)
- "Did you measure power?" / "What is measured, what modeled?" → Backup 29, 27 (정진님). 내 답은 B28 첫 줄까지만
- "Can't the float just send raw data?" → Backup 18
