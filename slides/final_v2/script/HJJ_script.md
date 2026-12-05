# HJJ script (S19 → S09, 4:05)

장마다 [시간 · 대략 단어 수]. 굵은 글씨는 강조해서 말할 곳, `→`는 그림에서 가리킬 곳이다.

---

## S19 · Background: Where a Trigger Starts [0:30 · ~70]

> **Thank you, Jeehwan.** Before our design, one piece of background.
> A float runs a **recursive** trigger. In this formula the new averages *a* and *ℓ* are built from the previous ones, the blue terms, so the trigger carries its past.
> This is a real sea-floor pressure record with a magnitude 3.1 earthquake. `→ blue line` Warmed up from nine o'clock, it fires once, on the quake. `→ red circle` Started cold at 180 seconds, it fires a **false event** before the quake.
> So where it starts matters.

## S20 · Background: Two Prior Fixes [0:35 · ~80]

> Splitting such a recursion is known.
> `→ first row` Belletti cuts one long run into blocks, and each block first **warms up** on the pages before it, the dashed bracket.
> `→ second row` Nehab instead **hands the state** at the end of one block to the next, the arrow. That is exact, but it needs the earlier blocks.
> Both assume one long run, cut once. `→ red lines` A float gets many short queries that start anywhere and overlap.
> So which page should each query warm up from?

## S06 · Observation: The Start Matters [0:35 · ~80]

> We measured what happens when that choice is left to each request.
> `→ request rows` Two requests ask for the same page 8 but start warming up at different pages, and request B misses an event that A finds.
> On 20 sea-floor pressure channels, after a lost message the re-asked list differed on **33 of 420 days**, 7.9 percent.
> The safe alternative, restarting at midnight, gives one answer, but reads a median **124 times** the pages.

## S02 · Our Answer [0:30 · ~70]

> So two needs are still open, **④ one answer per page** and **⑤ the fewest reads**. Our answer, **PACT**, closes both: warm up each page from a fixed page.
> Then every query gives one answer per page by design, from the fewest reads by proof, and hardware runs it.
> `→ chart` On the board all 460 requests were bit-exact, and a lookup read a median of **8 pages**, against **1,417** for a midnight restart.
> The next slides are **P**, **C** and **T**: the page-aligned start, the proof, and the hardware.

## S07 · Warm Up from a Fixed Page [0:30 · ~70]

> **P, page-aligned starts.** Page *k* always warms up from page *c(k)*: go back *L* pages, then down to a multiple of the start step *s*.
> `→ bottom row` Here *L* is 4 and *s* is 2, so pages 8 and 9 both start at page 4.
> `→ query bars` Query 1 asks pages 6 to 9, query 2 asks 8 to 13. Both compute page 8 from page 4, so page 8 gets **the same events**.
> *L* comes from the slowest time constant and the allowed error *ε*.

## S08 · Fewest Reads [0:30 · ~70]

> **C, certified fewest reads.** `→ bar` A query reads its *q* pages, one warm-up of *L* pages, and at most one start step *s*. We prove that no schedule without stored state reads fewer.
> The start step depends on the number of saved states *m*. `→ chart` With one saved state every page re-warms: **256 reads** for 64 pages. Two already reach **69**; more states only add logic.

## S09 · ③ Datapath on the Read Path [0:30 · ~70]

> **T, triggers in hardware.** `→ dashed box` Pages go from flash through a datapath beside it: page buffer, statistics, the recursion and the saved states, without passing through the processor.
> `→ firmware box` Firmware only sets each page's start.
> On the Artix-7 board at 50 megahertz this took **142 microseconds** per page read, page open and firmware included.

## S21 · ③ Datapath: Slots Keep the Runs [0:25 · ~60]

> Inside, each run keeps its own **state slot** across pages. `→ red marks` Firmware loads a slot only when a run starts; otherwise the keep bit holds the state.
> A slot is free again just as the next run needs it, so **three slots** serve every start: 7 % more cycles per page, where one slot per warm-up page would make the datapath two to four times larger.
> **Jeehwan will now show what it gives on real data.**

---

## Q&A에서 자주 나올 질문 (backup 연결)

- "Why not start each page from itself?" → B1
- "Why not a longer continuous warm-up?" → B2
- "How is ε chosen?" → B4
- "How do you differ from prior split recursions?" → B21 (S20 footer 링크)
- "What did you measure and what did you model?" → B20
