# I1. UART Protocol (Host ↔ Firmware)

| 항목 | 값 |
|---|---|
| 사이 | P6 Host (Python) ↔ P5 Firmware |
| 물리 | UART 8N1, 기본 115200 baud (`UART_BAUD_DEFAULT`). 양쪽이 같은 baud |
| encoding | **binary**, little-endian. BIOS에서 `j 10000000`으로 firmware를 실행한 뒤부터 적용 |
| 흐름 | Host가 요청 하나를 보내고, 그 응답이 끝날 때까지 다음 요청을 보내지 않는다 |

## 1. Frame

```
 Host -> Device :  [0xA5] [OP  u8] [LEN u16] [payload: LEN bytes]
 Device -> Host :  [0x5A] [TYPE u8] [LEN u16] [payload: LEN bytes]
```

- header 4 byte. checksum 없음 (v1)
- Device는 SYNC (0xA5)가 아닌 byte를 버리고 다음 0xA5를 찾는다
- LEN 최대 4100

## 2. 요청 (OP)

| OP | 이름 | payload | 응답 |
|---|---|---|---|
| 0x01 | `PING` | 없음 | `ACK` (payload: u32 version = 0x00010000) |
| 0x10 | `WRITE` | u32 offset, data[LEN−4] | `ACK` |
| 0x11 | `READ` | u32 offset, u32 nbytes | `DATA` |
| 0x20 | `SETCOEF` | int16 h[16] (32 byte) | `ACK` |
| 0x30 | `DETECT` | 12 byte (3절) | `RAW`* 또는 `EVENTS`*, 그다음 `END` |

`WRITE` / `READ` 조건: offset은 flash byte offset (0 … 262143), 4의 배수. data 길이와 nbytes는 4의 배수, 1 … 4096, offset + 길이 ≤ 262144.

`SETCOEF` 조건: Σ\|h\| ≤ 32767 (아니면 `ERR BAD_PARAM`). Firmware는 값을 저장하고 Accel `COEF` register에도 쓴다. 전원 후 `SETCOEF` 전에 `DETECT`가 오면 `ERR BAD_PARAM`.

## 3. DETECT

```
 offset  size  field
 0       u8    exec        0 = HOST, 1 = SW_ISP, 2 = HW_ISP
 1       u8    mode        bit 0-6: 0 = FIXED, 1 = ADAPTIVE, 2 = ROBUST (02-algorithm 3.5),
                          3 = RUNNING (v3, 02-algorithm 3.6; HW_ISP only, SW_ISP -> ERR BAD_PARAM)
                          bit 7 (DETECT_FLAG_HISTORY, v3, Q27): start_page > 0이면 filter를 start_page 앞
                          15 sample부터 시작한다 (firmware가 page start_page − 1의 끝 15 sample을 읽어 HW는
                          ACCEL HIST에, SW는 history 칸에 넣는다). 0이면 지금과 같다 (filter를 0에서 시작)
 2       u16   K           Q8.8, used if ADAPTIVE, ROBUST or RUNNING (must be >= 1)
 4       i32   tau         FIXED: threshold (must be >= 0)
                          RUNNING: sb | (sa << 4) | (ss << 8) | (L << 12) | rev << 16 | st << 20 (sa: v4 2026-12-02, 0 = running mean, 1 .. RM_SHIFT_MAX = recursive STA/LTA, 02-algorithm 3.7), sb, ss in 0 .. RM_SHIFT_MAX,
                          L in 0 .. RM_L_MAX (lookback, v3 2026-11-30, 02-algorithm 3.6.1),
                          rev = RM_TAU_REV bit (backward-pass start, 02-algorithm 3.6.3, Q31; only with L = 0),
                          st in 0 .. RM_SHIFT_MAX (bits [23:20], v4 2026-12-04): >= 2 = programmable stagger (02-algorithm 3.6.4)
                          with the history flag, needs (RM_SLOTS - 1) * st >= L >= 1 and rev = 0; 0, 1 = as before
                          other bits 0
 8       u16   start_page  0 .. 63
 10      u16   npages      1 .. 64, start_page + npages <= 64
```

- sample 번호 n과 page 번호 j는 **start_page를 0으로 센다** (`02-algorithm.md` 1절)
- exec = HOST일 때 mode, K, tau, coef 설정 여부는 **검사하지 않고 무시**한다 (PC가 계산한다). exec, start_page, npages는 검사한다
- 모든 exec에서 DETECT 시작 때 Firmware는 flash의 열린 page를 닫는다 (I3 `FLASH_CTRL`)

## 4. 응답 (TYPE)

| TYPE | 이름 | payload | 언제 |
|---|---|---|---|
| 0x01 | `ACK` | 요청별 (보통 없음) | PING, WRITE, SETCOEF 성공 |
| 0x11 | `DATA` | bytes | READ |
| 0x21 | `RAW` | u16 page j, u16 0, data[4096] | HOST mode, page마다 |
| 0x22 | `EVENTS` | u16 page j, u16 n, record[n] (8 byte씩) | ISP mode, **n ≥ 1인 page만** |
| 0x2F | `END` | 20 byte (아래) | DETECT 끝 |
| 0x7F | `ERR` | u8 code, u8 op | 실패 (그 요청은 끝) |

`END` payload:

```
 0   u32  n_events     total events reported
 4   u32  t_dev        cycles (COUNTER_RST right after DETECT parsed,
                               read right before END is sent)
 8   u32  t_tx         cycles spent inside UART send functions (part of t_dev)
 12  u32  drop         total dropped events (02-algorithm 4.3)
 16  u16  npages_done
 18  u16  flags        bit0 = drop > 0, other bits 0
```

- `t_tx`: Firmware는 frame을 보내는 함수의 시작과 끝에서 cycle counter를 읽어 차이를 누적한다. 처리 시간 `t_proc = t_dev − t_tx`

- event record와 순서: `02-algorithm.md` 4절. 마지막 page의 `EVENTS`는 flush event를 포함해 한 번만 보낸다

## 5. Error code

| code | 이름 | 뜻 |
|---|---|---|
| 0x01 | `BAD_OP` | 모르는 OP |
| 0x02 | `BAD_LEN` | LEN이 OP와 맞지 않음 |
| 0x03 | `BAD_RANGE` | offset, 길이, page 범위 밖 |
| 0x04 | `BAD_PARAM` | exec, mode, K, tau, coef 조건 위반 |
| 0x05 | `HW_TIMEOUT` | Accel 또는 DMAC가 1,000,000 cycle 안에 끝나지 않음 |

## 6. 시간 측정 (Host)

- T_e2e 시작: `DETECT` frame의 마지막 byte를 보낸 직후 (`flush` 후 `time.perf_counter()`)
- T_e2e 끝: `END` frame의 마지막 byte를 받은 순간. HOST mode는 여기에 PC detection 시간을 더한다
- `WRITE`는 측정하지 않는다

## 7. Byte 수 (α 계산용)

| mode | UART로 device → host |
|---|---|
| HOST | npages × (4 + 4100) + (4 + 20) |
| ISP | Σ_{page with n ≥ 1} (4 + 4 + 8n) + (4 + 20) |
