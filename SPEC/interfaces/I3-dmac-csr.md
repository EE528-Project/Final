# I3. DMAC CSR (Firmware ↔ DMAC)

| 항목 | 값 |
|---|---|
| 사이 | P5 Firmware ↔ P4 DMAC |
| base | `ADDR_DMA = 0x8000_0200` (P03 그대로, M7) |
| 변경 | P03 CSR에 `PSEL` bit 하나 추가. 나머지 의미는 P03 그대로 |

## 1. Register map

| offset | 이름 | 쓰기 | 읽기 |
|---|---|---|---|
| 0x00 | `REG0` | bit0 `EN` (1 = 시작), bit1 `DIR`, bit2 `PSEL` | bit0 `BUSY` (1 = 옮기는 중), bit1 `DIR`, bit2 `PSEL` |
| 0x04 | `LEN` | [15:0] 옮길 word 수 (1 … 65535) | |
| 0x08 | `SRC` | memory 쪽 byte address (`ADDR_FLASH + offset`). DMAC는 bits[17:2]만 쓴다 | |
| 0x0C | `DST` | peripheral 쪽 byte address. sorter: `0x8000_0108`. Accel: 무시 (0을 쓴다) | |
| 0x10 | `FLASH_CTRL` | bit0 `CLOSE_PAGES`: 1을 쓰면 flash의 `close_pages`에 1 clock pulse (두 port의 열린 page를 닫음). BUSY 중에는 무시 | 0 |

| field | 값 |
|---|---|
| `DIR` | 0 = memory → peripheral, 1 = peripheral → memory |
| `PSEL` | 0 = `IO_PORT0` (sorter, P03), 1 = `IO_PORT1` (Accel) |

## 2. 규칙

- BUSY 중에는 LEN, SRC, DST, REG0 쓰기를 받지 않는다 (P03 그대로)
- `PSEL = 1`이면 `DIR = 0`만 쓴다. `PSEL = 1, DIR = 1`은 정의하지 않는다 (Firmware가 쓰지 않는다)
- P03의 "`sw` 직후 `lw`" 동작 유지: EN = 1을 쓴 직후 REG0을 읽으면 BUSY = 1이 보인다
- memory 읽기는 I4의 `rdy`를 따른다 → page를 처음 읽을 때 `TR_CYCLES`만큼 늦어진다
- `PSEL = 0`이면 `IO_PORT1_EN = 0`, `PSEL = 1`이면 `IO_PORT0_EN = 0` (선택되지 않은 port는 조용히)
- **모든 DETECT 시작 때 Firmware는 `FLASH_CTRL = CLOSE_PAGES`를 쓴다** (세 mode 모두). 이전 요청이 열어 둔 page 때문에 첫 tR가 빠지는 일을 막는다
- HW_ISP에서 page 하나: `LEN = 1024`, `SRC = ADDR_FLASH + (start_page + j) * 4096`, `DST = 0`, `REG0 = EN | PSEL`

## 3. 완료

- 마지막 word를 peripheral에 쓴 clock에 BUSY = 0
- Firmware는 BUSY = 0을 본 뒤 Accel `STATUS.DONE`을 따로 기다린다 (Accel pipeline latency)
