# I9. QSPI flash read port (v4, 2026-12-01, E2; ARGUMENT 14절)

| 항목 | 값 |
|---|---|
| 사이 | P4 DMAC (requester, I4 그대로) ↔ `qspi_flash_port` (responder) ↔ board의 QSPI NOR flash (Arty A7 구성용 flash) |
| 목적 | flash emulator (P2) 대신 실제 SPI flash에서 page를 읽는다. DMAC 쪽 interface (I4)는 바꾸지 않는다 |
| clock | `clk` 50 MHz, SCK = clk / 2 = 25 MHz (board에서는 STARTUPE2 `USRCCLKO`로 냄) |

## 1. flash 쪽 신호

| 신호 | 방향 | 뜻 |
|---|---|---|
| `qspi_cs_n` | out | chip select (active low) |
| `qspi_sck` | out | serial clock (clk / 2, idle low, mode 0) |
| `qspi_dq_o[3:0]`, `qspi_dq_oe[3:0]`, `qspi_dq_i[3:0]` | inout 분리 | DQ0 = MOSI (명령 · 주소), DQ0–3 = data (quad 출력) |

## 2. 동작

- **명령:** Quad Output Fast Read (0x6B): 명령 8 bit (DQ0), 주소 24 bit (DQ0, MSB 먼저), dummy 8 SCK, data는 DQ3–0에서 SCK마다 4 bit (byte마다 상위 nibble 먼저)
- **byte 순서:** word w = flash byte (4·(BASE + w) + 0 … 3)를 little-endian으로 (byte 0이 bit 7:0). BASE = `ISP_QSPI_BASE_WORD` (bitstream 뒤 영역, board 작업 때 정함; 시뮬레이션은 0)
- **연속 읽기:** 받아들인 읽기의 다음 주소 (w + 1)를 CS를 내리지 않고 계속 읽어 둔다 (prefetch 1 word). 다음 요청이 그 주소면 바로 `rdy`, 아니면 CS를 올렸다가 (최소 2 SCK) 새 명령으로 다시 시작
- **I4 규칙:** `rdy = 1`은 그 clock의 읽기 요청의 data가 준비된 때. 받아들인 읽기의 data는 다음 clock `dma_dout`. 쓰기는 지원하지 않는다 (`rdy = 0`, board flash는 Vivado `program_hw_cfgmem`으로 씀)
- **시간 (설계값):** 새 시작 = 명령 8 + 주소 24 + dummy 8 = 40 SCK, word당 8 SCK. 4 KB page = 40 + 1,024 × 8 = 8,232 SCK = 16,464 clock (329 µs at 50 MHz)
