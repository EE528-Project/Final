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
| 0x40 + 4i | `COEF[i]`, i = 0..15 | R/W | bits[15:0] = h[i] (int16). 읽으면 sign-extend. BUSY 중 쓰기 무시 |

reset 값: 모두 0.

## 2. CTRL 명령

한 번에 **bit 하나만** 1로 쓴다. 두 개 이상이면 아무 일도 하지 않는다.

| bit | 이름 | 동작 |
|---|---|---|
| 0 | `RESET` | 언제든. BUSY 중이면 pass 중단. 확정 상태 (filter 15 sample, open event, NSAMP), FIFO, DROP, SUM, DONE, BUSY를 0으로. **TAU, COEF는 유지** |
| 1 | `ARM_STATS` | BUSY면 무시. pass 1 시작 (3절) |
| 2 | `ARM_DETECT` | BUSY이거나 **EVCNT ≠ 0이면 무시.** pass 2 시작 (3절) |
| 3 | `FLUSH` | BUSY이거나 **EVCNT ≠ 0이면 무시.** open event가 있으면 FIFO에 넣고 닫는다 (FIFO가 비어 있으므로 버려지지 않는다) |
| 4 | `POP` | **BUSY면 무시.** EVCNT > 0이면 맨 앞 event를 지운다 |

## 3. Pass 동작

```
  ARM_*        : BUSY=1, DONE=0, SUM=0, working state <- committed state
  while BUSY   : accept words on I5 (exactly PAGE_WORDS = 1024 words)
                 each word = 2 samples (bits[15:0] first)
                 y[n] per 02-algorithm 2, SUM += |y[n]|
                 DETECT only: compare with TAU, event open/update/close,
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
- **latency:** 마지막 word를 받은 뒤 32 cycle 안에 DONE
- BUSY가 아닐 때 I5로 들어온 word는 무시
- event pos는 NSAMP 기준의 전체 n (요청 시작부터)
- TAU는 ARM 시점의 값을 pass 끝까지 쓴다

## 4. Firmware 사용 순서 (page 하나)

```
  [ADAPTIVE] CTRL = ARM_STATS ; start DMA (I3) ; wait DMA idle ; wait STATUS.DONE
  [ADAPTIVE] tau = tau_from_sum(SUM, K)
  [FIXED]    tau = TAU from request
  TAU = tau                                   (every page, both modes)
  CTRL = ARM_DETECT ; start DMA ; wait DMA idle ; wait STATUS.DONE
  while EVCNT > 0: read EV_POS, EV_PEAK ; CTRL = POP
  [last page] CTRL = FLUSH ; while EVCNT > 0: read, POP
```
