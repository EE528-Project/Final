# 03. Architecture

## 1. 실제 SSD와의 대응

| 실제 SSD | 우리 FPGA |
|---|---|
| Host CPU | PC + Python (P6) |
| Host link (PCIe) | UART, 기본 115200 baud (일부러 좁은 link) |
| Controller + FTL | RISC-V + C firmware (P5) |
| NAND flash + page register | Flash Emulator: 256 KB BRAM + page 열기 latency (P2) |
| Internal data path | DMAC (P4) |
| ISP engine | ISP Accelerator (P3) |

## 2. Block diagram

```
  +-----------------------------+
  |  HOST (PC, Python)  P6, P1  |
  +--------------+--------------+
                 |  I1  UART binary protocol
  ===============|==============================================  FPGA
                 v
  +--------------+--------------+     AHB (core is the only master)
  |  FIRMWARE  (RISC-V)  P5     |------+--------------+--------------+
  +-----------------------------+      |              |              |
                                   I3 DMA CSR     I2 ACCEL CSR    I6 FLASH (AHB)
                                   0x8000_0200    0x8000_0300    0x2000_0000
                                       |              |              |
                                  +----+-----+   +----+-----+   +----+-----+
                                  |  DMAC    |   |  ISP     |   |  FLASH   |
                                  |  P4      |   |  ACCEL   |   |  EMU     |
                                  |          |   |  P3      |   |  P2      |
                                  +-+--+--+--+   +----+-----+   +----+-----+
                                    |  |  |  I5       |              |
                                    |  |  +-----------+              |
                                    |  |  (IO_PORT1)                 |
                                    |  +--- IO_PORT0 --> sorter      |
                                    |       (P03, kept)              |
                                    +----------- I4 -----------------+
                                         (memory port, was DMEM)
```

- **DMEM (1 KB)은 제거**하고 그 자리 (DMAC의 memory port)에 Flash Emulator를 연결한다
- P03 sorter + DMA 기능은 flash를 memory로 써서 유지된다

## 3. 실행 mode

| mode (I1 `exec`) | 계산 | flash 읽기 | UART로 가는 것 |
|---|---|---|---|
| `HOST` (0) | PC | Firmware가 AHB로 (I6) | raw page 전부 |
| `SW_ISP` (1) | RISC-V C | Firmware가 AHB로 (I6) | event만 |
| `HW_ISP` (2) | Accelerator | DMAC가 I4 → I5 | event만 |

세 mode 모두 `02-algorithm.md`의 같은 결과를 낸다.

## 4. HW_ISP 요청 하나의 순서

```
 HOST                         FIRMWARE                          HW
  |-- DETECT(exec=HW, mode,     |                                 |
  |    K/tau, start, npages) -->|                                 |
  |                             |-- COUNTER_RST                   |
  |                             |-- DMA FLASH_CTRL.CLOSE_PAGES -->| no open page
  |                             |-- ACCEL CTRL.RESET ------------>| clear state, FIFO
  |                  +----------+ for j = 0 .. npages-1:          |
  |                  |          | [ADAPTIVE]                      |
  |                  |          |-- ACCEL CTRL.ARM_STATS -------->|
  |                  |          |-- DMA page j, PSEL=1 ---------->| flash: tR (new page)
  |                  |          |<-- DMA done, ACCEL DONE --------| SUM_j
  |                  |          |-- tau = tau_from_sum(SUM_j, K)  |
  |                  |          | [ROBUST] (02-algorithm 3.5)     |
  |                  |          |-- ACCEL CTRL.ARM_STATS -------->|
  |                  |          |-- DMA page j, PSEL=1 ---------->| flash: tR (new page)
  |                  |          |<-- DMA done, ACCEL DONE --------| BSUM[16]
  |                  |          |-- candidates L_1..L_4 (fw)      |
  |                  |          |-- ACCEL LOC_IDX, LOC_DATA x64 ->| LOC table
  |                  |          |-- ACCEL CTRL.ARM_STATS -------->|
  |                  |          |-- DMA page j, PSEL=1 ---------->| flash: no tR (open)
  |                  |          |<-- DMA done, ACCEL DONE --------| LSUM[5]
  |                  |          |-- c*, tau = tau_from_sum(S_c*, K), LOC_SEL = c*
  |                  |          | [all modes]                     |
  |                  |          |-- ACCEL TAU = tau ------------->|
  |                  |          |-- ACCEL CTRL.ARM_DETECT ------->|
  |                  |          |-- DMA page j, PSEL=1 ---------->| flash: no tR (open)
  |                  |          |<-- DMA done, ACCEL DONE --------| events -> FIFO,
  |                  |          |-- pop all events                | commit state
  |<-- EVENTS(j, list)  (only if list not empty) ---------------- |
  |                  +----------+                                 |
  |                             |-- ACCEL CTRL.FLUSH ------------>| close open event
  |                             |-- pop events -> add to last page's EVENTS
  |<-- END(stats) --------------|                                 |
```

- 마지막 page의 EVENTS frame은 flush event까지 포함해서 **한 번만** 보낸다 (FLUSH 후 보낸다)

## 5. SW_ISP, HOST 요청의 순서

```
 both: at start COUNTER_RST, DMA FLASH_CTRL.CLOSE_PAGES

 SW_ISP, per page j:
   read 1024 words from FLASH via AHB      (first access to page -> tR wait via HREADY)
   [ADAPTIVE] compute y over page, SUM, tau = tau_from_sum(SUM, K)
   [ROBUST]   compute y over page, block sums, candidates, S_c, c*, tau = tau_from_sum(S_c*, K)
   detect over page (same y; ROBUST: d = y - L_c*), page limit 64, keep state
   send EVENTS(j) if not empty
 end: flush -> last page EVENTS, END

 HOST, per page j:
   read 1024 words from FLASH via AHB
   send RAW(j, 4096 bytes)
 end: END
 PC: run golden detection on received pages (time counted in T_e2e)
```

- SW_ISP는 page 하나의 y를 buffer (2048 × int32 = 8 KB)에 두고 SUM과 detect에 재사용해도 된다
- SW_ISP의 flash 읽기도 tR를 낸다 (공정한 비교)

## 6. P03에서 바뀌는 것 (P4 책임)

| 항목 | P03 | 변경 |
|---|---|---|
| DMEM 1 KB (M8) | 있음 | 제거, `ENABLE_M8 = 0` |
| DMAC `AWIDTH` | 8 | **16** (flash 64K word) |
| DMAC memory port | DMEM port 1 | Flash Emulator DMA port (I4), `rdy` 추가 |
| DMAC `IO_PORT1` | 비어 있음 | ISP Accelerator stream (I5) |
| DMAC CSR | en, dir, len, src, dst | `PSEL` bit 추가 (I3) |
| interconnect M2 | 꺼짐 | Accel CSR, `0x8000_0300`, `WIDTH_M2 = 8` |
| interconnect M9 | 꺼짐 | Flash AHB, `0x2000_0000`, `WIDTH_M9 = 18` |
| P03 testbench | DMEM `0x8000_1000` 사용 | flash 주소로 수정해서 regression 유지 |
