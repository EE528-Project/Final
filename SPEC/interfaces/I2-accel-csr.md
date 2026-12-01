# I2. ISP Accelerator CSR (Firmware ↔ Accel)

| 항목 | 값 |
|---|---|
| 사이 | P5 Firmware ↔ P3 Accelerator (AHB slave, P4가 연결) |
| base | `ADDR_ACCEL = 0x8000_0300` (interconnect M2, `WIDTH_M2 = 8`) |
| 접근 | 32-bit word (`lw`/`sw`)만. 다른 크기는 정의하지 않음 |
| wait | 없음 (`HREADYOUT = 1`) |
| bus 규칙 | `01-conventions.md` 5절. 특히 **`sw` 직후 `lw`도 쓰기가 반영된 값** (예: `CTRL = POP` 직후 `EVCNT`는 줄어든 값) |

## 1. Register map

| offset | 이름 | R/W | 내용 |
|---|---|---|---|
| 0x00 | `CTRL` | W | 명령 (2절). 읽으면 0 |
| 0x04 | `STATUS` | R | bit0 `BUSY`, bit1 `DONE` (pass 끝, 다음 ARM 또는 RESET까지 1), bit2 `DROPPED` (= `DROP != 0`, RESET으로만 0), bit3 `OPEN` (확정 상태에 열린 event가 있음, 실시간) |
| 0x08 | `TAU` | R/W | int32 threshold. BUSY 중 쓰기 무시 |
| 0x0C | `SUM` | R | 마지막으로 끝난 pass의 SUM (uint32) |
| 0x10 | `EVCNT` | R | FIFO 안 event 수 (0 … 64) |
| 0x14 | `EV_POS` | R | FIFO 맨 앞 event의 pos (EVCNT = 0이면 0) |
| 0x18 | `EV_PEAK` | R | FIFO 맨 앞 event의 peak (EVCNT = 0이면 0) |
| 0x1C | `DROP` | R | RESET 이후 버린 event 수 |
| 0x20 | `NSAMP` | R | 확정된 sample 수 = 다음 확정 sample의 n (debug) |
| 0x24 | `RM_CTL` | R/W | **v3 RUNNING (2026-11-30, Q28).** bit0 `EN`, bit1 `KEEP` (lookback, 2026-11-30, Q29), bits[7:4] sb, bits[11:8] ss (`02` 3.6), bits[13:12] `LOAD`, bits[15:14] `OUT`, bit16 `MULTI` (staggered lookback, `02` 3.6.2, Q30), bit17 `REV` (backward-pass start, `02` 3.6.3, Q31). **v4 2026-12-02: bits[21:18] `SA` (`02` 3.7 recursive STA/LTA; 0 = 3.6 running mean). SA ≠ 0이면 slot마다 짧은 평균 As를 두고 ARM에서 RM_S0을 같이 싣고 (KEEP / LOAD 규칙은 Sd와 같음), DETECT는 d[n] 대신 v[n] = As >> 16을 τ[n]과 비교한다 (peak = v).** EN = 1이면 DETECT가 d[n]과 τ[n]을 RUNNING으로 만든다 (LOC_SEL, TAU 대신). state는 DETECT ARM에서만 싣고 DETECT pass에서만 갱신한다. MULTI = 0: slot 0만 쓴다 (KEEP = 1이면 다시 싣지 않음, `02` 3.6.1). MULTI = 1: DETECT ARM에서 slot LOAD만 RM_B0 / RM_S0을 싣고 (KEEP 무시; **v4 2026-12-01: LOAD ≥ RM_SLOTS이면 어떤 slot도 싣지 않음 (no-load, `02` 3.6.4)**), 모든 slot이 갱신되며 slot OUT이 d[n], τ[n]을 낸다. REV = 1이면 REPLAY_DETECT가 page buffer를 끝 word부터 거꾸로 읽고 word 안 두 sample의 순서를 바꾸며, filter working history를 0으로 시작하고, event를 FIFO에 넣지 않으며 (DROP도 세지 않음), pass 끝에 history · 열린 event · sample 수를 commit하지 않는다 (Bm, Sd만 위의 규칙대로 바뀜). ARM_DETECT (stream)에는 영향 없음. RESET이 0으로. BUSY 중 쓰기 무시 |
| 0x28 | `RM_K` | R/W | v3. RUNNING K (bits[15:0], Q8.8). RESET 0. BUSY 중 쓰기 무시 |
| 0x2C | `RM_B0` | R/W | v3. ARM 때 기저선 상태 Bm에 넣는 값 (int32, Q.16). RESET 0. BUSY 중 쓰기 무시 |
| 0x30 | `RM_S0` | R/W | v3. ARM 때 scale 상태 Sd에 넣는 값 (uint32, Q.16). RESET 0. BUSY 중 쓰기 무시 |
| 0x40 + 4i | `COEF[i]`, i = 0..15 | R/W | bits[15:0] = h[i] (int16). 읽으면 sign-extend. BUSY 중 쓰기 무시 |
| 0x80 + 4b | `BSUM[b]`, b = 0..15 | R | 마지막으로 끝난 pass의 block 합 B[b] (int32, `02` 3.5). ARM에서 0, block의 마지막 word에서 씀 |
| 0xC0 + 4c | `LSUM[c]`, c = 0..4 | R | 마지막으로 끝난 pass의 S_c = Σ\|y − L_c[b]\| (uint32). `LSUM[0]` = `SUM` (L_0 = 0) |
| 0xD4 | `LOC_IDX` | R/W | LOC table 위치 (6 bit) = 16·(c − 1) + b, c = 1..4. `LOC_DATA`를 쓸 때마다 +1 (63 다음 0). BUSY 중 쓰기 무시 |
| 0xD8 | `LOC_DATA` | W | `LOC_IDX` 위치에 L_c[b] 쓰기 (bits[16:0], 2의 보수. `02` 3.5에서 \|L\| ≤ 32767). 읽으면 0. BUSY 중 무시 |
| 0xDC | `LOC_SEL` | R/W | DETECT에서 뺄 후보 c (0..4). 0이면 L = 0 (FIXED, ADAPTIVE). 0..4가 아닌 값이나 BUSY 중 쓰기는 무시 |
| 0xE0 + 4i (i = 0..7) | `HIST[i]` | R/W | **v3 (2026-11-30, branch `tmp`, Q27).** 확정 filter history: word i = {hist[2i+1], hist[2i]} (하위 16 bit = hist[2i]), hist[0] = 가장 최근 sample x[n−1] … hist[14] = x[n−15]. word 7의 상위 16 bit는 쓰지 않고 0으로 읽힌다. RESET이 0으로 만든다. RESET 뒤, 첫 ARM 전에 쓰면 요청이 그 15 sample부터 filter를 시작한다 (page j 하나만 요청해도 전체 log와 같은 답). BUSY 중 쓰기는 무시 |

reset 값: 모두 0 (LOC table 포함).

- `BSUM`, `LSUM`, `LOC_*`는 ROBUST mode (`02` 3.5, Q13)용이다. FIXED / ADAPTIVE firmware는 쓰지 않는다

## 2. CTRL 명령

한 번에 **bit 하나만** 1로 쓴다. 두 개 이상이면 아무 일도 하지 않는다.

| bit | 이름 | 동작 |
|---|---|---|
| 0 | `RESET` | 언제든. BUSY 중이면 pass 중단. 확정 상태 (filter 15 sample, open event, NSAMP), FIFO, DROP, SUM, DONE, BUSY, `BSUM`, `LSUM`, `LOC_IDX`, `LOC_SEL`, `RM_*` (v3)을 0으로. **TAU, COEF, LOC table은 유지** |
| 1 | `ARM_STATS` | BUSY면 무시. pass 1 시작 (3절) |
| 2 | `ARM_DETECT` | BUSY이거나 **EVCNT ≠ 0이면 무시.** pass 2 시작 (3절) |
| 3 | `FLUSH` | BUSY이거나 **EVCNT ≠ 0이면 무시.** open event가 있으면 FIFO에 넣고 닫는다 (FIFO가 비어 있으므로 버려지지 않는다) |
| 4 | `POP` | **BUSY면 무시.** EVCNT > 0이면 맨 앞 event를 지운다 |
| 5 | `REPLAY_STATS` | **v3 (`PAGE_BUFFER` = 1, 2026-11-29, branch `tmp`, Q26).** `ARM_STATS`와 같지만 word를 I5 stream 대신 **page buffer**에서 1 word / clock으로 받는다. page buffer = 마지막 stream pass가 받은 `PAGE_WORDS`개 word (stream에서 받은 word는 늘 buffer에도 쓴다). BUSY면 무시 |
| 6 | `REPLAY_DETECT` | v3. `ARM_DETECT`와 같지만 page buffer에서 받는다. BUSY이거나 EVCNT ≠ 0이면 무시 |

## 3. Pass 동작

```
  ARM_*        : BUSY=1, DONE=0, SUM=0, BSUM=0, LSUM=0, working state <- committed state
  while BUSY   : accept words on I5 (exactly PAGE_WORDS = 1024 words)
                 each word = 2 samples (bits[15:0] first)
                 y[n] per 02-algorithm 2, SUM += |y[n]|
                 every pass (02-algorithm 3.5, b = block of n in the pass):
                              BSUM[b] = sum of y over block b
                              LSUM[c] += |y[n] - L_c[b]|, c = 1..4 (L from the LOC table)
                 DETECT passes (v3): at ARM_DETECT / REPLAY_DETECT, Bm <- RM_B0, Sd <- RM_S0 unless RM_CTL.KEEP
                              (MULTI: only slot LOAD); if RM_CTL.EN, every slot's Bm, Sd per 02-algorithm 3.6
                              (STATS passes leave the state unchanged)
                 DETECT only: d[n] = y[n] - L_LOC_SEL[b]  (LOC_SEL = 0: d = y),
                              RM_CTL.EN = 1 (v3): d[n], tau[n] per 02-algorithm 3.6,
                              compare d with TAU (EN: tau[n]), event open/update/close (peak = d),
                              closed_count += 1 for each closed event;
                              if closed_count <= 64: push to FIFO
                              else: DROP++ (event lost)
                              (FIFO is empty at ARM_DETECT and POP is ignored
                               while BUSY, so this equals 02-algorithm 4.3)
  after the 1024th word's results are complete:
                 BUSY=0, DONE=1
                 DETECT only: committed state <- working state
                 STATS:       committed state unchanged
```

- **처리량:** 매 clock word 하나 (2 sample)를 받을 수 있어야 한다 (I5에 멈춤 신호 없음). word 사이에 빈 clock이 있어도 된다 (I5 2절)
- **latency:** 마지막 word를 받은 뒤 32 cycle 안에 DONE (v3 RUNNING의 3 stage를 넣어 7 cycle)
- BUSY가 아닐 때 I5로 들어온 word는 무시
- event pos는 NSAMP 기준의 전체 n (요청 시작부터)
- TAU, LOC table, LOC_SEL은 ARM 시점의 값을 pass 끝까지 쓴다 (BUSY 중 쓰기 무시)
- block b는 pass 안의 word 번호 >> 6 (word = 2 sample, block = 128 sample)

## 4. Firmware 사용 순서 (page 하나)

```
  [ADAPTIVE] CTRL = ARM_STATS ; start DMA (I3) ; wait DMA idle ; wait STATUS.DONE
  [ADAPTIVE] tau = tau_from_sum(SUM, K)
  [ROBUST]   CTRL = ARM_STATS ; start DMA ; wait DMA idle ; wait STATUS.DONE
  [ROBUST]   read BSUM[0..15] ; L_1..L_4 per 02-algorithm 3.5
  [ROBUST]   LOC_IDX = 0 ; LOC_DATA x 64 (c = 1..4, b = 0..15 for each c)
  [ROBUST]   CTRL = ARM_STATS ; start DMA ; wait DMA idle ; wait STATUS.DONE
  [ROBUST]   read LSUM[0..4] ; c* = smallest c with min LSUM
  [ROBUST]   tau = tau_from_sum(LSUM[c*], K) ; LOC_SEL = c*
  [RUNNING]  CTRL = ARM_STATS ; start DMA ; wait ; read BSUM[0..15] ; Sy, m (02-algorithm 3.6)
  [RUNNING]  LOC_IDX = 0 ; LOC_DATA x 16 = m (L_1)
  [RUNNING]  CTRL = REPLAY_STATS ; wait ; S1 = LSUM[1]
  [RUNNING]  RM_B0 = Sy << 5 ; RM_S0 = S1 << 5 ; RM_K = K ; RM_CTL = EN | sb << 4 | ss << 8
  [RUNNING, L > 0 (02 3.6.1), per requested page a, s = max(0, a - L)]
             CTRL = RESET ; [history flag, s > 0] HIST = page s - 1 tail
             page s      : as [RUNNING] above, then DETECT ; events popped and dropped ; FLUSH
             pages s+1..a: RM_CTL = EN | KEEP | sb << 4 | ss << 8 ; TAU = 0 ; CTRL = ARM_DETECT ; start DMA ; wait
                           (no STATS pass) ; pages < a: events popped and dropped ; FLUSH
             page a      : events kept (pos - (a - s) * PAGE_SAMPLES + j * PAGE_SAMPLES), drop = DROP after - before
  [RUNNING, staggered (02 3.6.2): history flag, L <= RM_SLOTS - 1, one run per request]
             CTRL = RESET ; [s > 0] HIST = page s - 1 tail ; for k = s .. last:
             passes 1, 2 as [RUNNING] ; RM_CTL = EN | MULTI | ((k - s) mod 3) << 12 | (slot of page max(s, k - L)) << 14 | sb << 4 | ss << 8
             TAU = 0 ; CTRL = REPLAY_DETECT ; wait ; pop, FLUSH, pop (k < start: dropped; else pos rebased, drop counted)
  [RUNNING, backward-pass start (02 3.6.3), per requested page a]
             passes 1, 2 as [RUNNING] (history flag rule unchanged)
             RM_CTL = EN | REV | sb << 4 | ss << 8 ; TAU = 0 ; CTRL = REPLAY_DETECT ; wait     (no events, nothing committed)
             RM_CTL = EN | KEEP | sb << 4 | ss << 8 ; CTRL = REPLAY_DETECT ; wait ; pop, FLUSH, pop
  [FIXED]    tau = TAU from request
  TAU = tau                                   (every page, all modes)
  CTRL = ARM_DETECT ; start DMA ; wait DMA idle ; wait STATUS.DONE
  while EVCNT > 0: read EV_POS, EV_PEAK ; CTRL = POP
  [last page] CTRL = FLUSH ; while EVCNT > 0: read, POP

  v3 (PAGE_BUFFER = 1, PAGE_SCOPED_EVENTS = 1): only the first pass of a page uses DMA.
  ROBUST pass 2 and the DETECT pass of ADAPTIVE / ROBUST use CTRL = REPLAY_STATS /
  REPLAY_DETECT and wait STATUS.DONE (no DMA). FIXED keeps ARM_DETECT + DMA (single pass).
  FLUSH + pop after every page (page-scoped events).
```

- 요청 시작의 `CTRL = RESET`이 `LOC_SEL = 0`으로 만들므로 FIXED / ADAPTIVE는 `LOC_*`를 쓰지 않아도 L = 0이다
- ROBUST의 2, 3번째 전송은 같은 page라 flash tR이 없다 (I4)
