# P4. DMAC Extension, SoC Integration, Synthesis (RTL)

**Owner:** LJH  **Block:** B3 + 통합  **Interfaces:** I3 (제공), I4, I5 (DMAC 쪽), I2 / I6 (연결)

## 목표

P03 SoC를 이 repo로 가져오고, DMAC를 확장하고, Flash와 Accel을 연결해 board에서 돌아가는 bitstream을 만든다. P03 기능은 유지한다.

## 소유 파일

```
 hw/  (P03 copy: Vivado project, constraints, P03 RTL, tb/given, tb/mine)
 RTL_DIR/DMAController.v
 RTL_DIR/riscv_core/RVCORE_TOP_AHB.v
 RTL_DIR/FPGA_TOP.v             (BAUD_RATE variants only)
 hw/tb/isp/tb_dmac_isp.v, hw/tb/isp/tb_soc_isp.v
 fw/lib/  (P03 151_library copy; isp_defs.h is P1's)
```

## 변경 목록 (`03-architecture.md` 6절)

| 항목 | 변경 |
|---|---|
| DMAC | `AWIDTH` 8 → 16, `PSEL` (I3), `IO_PORT1` = I5, memory port `rdy` (I4) |
| DMAC bus address | `I_BUS_ADDR`는 CSR 창 (`PORT6_ADDR`, 8 bit)만 쓰므로 16 bit로 zero-extend |
| DMEM | 제거, `ENABLE_M8 = 0` |
| M2 | `isp_accel`, base `0x8000_0300`, `WIDTH_M2 = 8`, `ENABLE_M2 = 1` |
| M9 | `flash_emu`, base `0x2000_0000`, `WIDTH_M9 = 18`, `ENABLE_M9 = 1` |
| P03 sorter DMA | memory 쪽이 flash로 바뀜. P03 testbench와 `uart_sorter_dma.c`의 `DMEM` 주소를 flash 주소로 |
| interconnect 입력 | P03은 `HREADYOUTM2`, `HREADYOUTM9`를 `1'b0`, `HRDATAM2`를 0으로 묶어 두었다. **반드시 새 slave 출력으로 바꾼다** (안 바꾸면 bus가 멈춘다) |
| DMAC port 선택 | `PSEL`에 따라 선택되지 않은 port의 `EN = 0` (I3 2절) |
| sorter DMA 주소 | AWIDTH 16에서도 sorter에는 `O_IO_PORT0_ADDR[5:0]`만 연결한다. DST `0x8000_0108` → word `0x0042` → 아래 6 bit = 2 (REG2). 올바른지 regression으로 확인 |
| DMAC `FLASH_CTRL` | I3 0x10 register 추가, flash `close_pages`에 연결 |

## Task

| ID | 내용 | MS | 의존 |
|---|---|---|---|
| T4.1 | P03을 `hw/`, `fw/lib/`로 가져오기. Vivado에서 열리고 P03 testbench 통과 확인. **P03 core가 `HREADYOUT = 0`에서 멈추는지 확인** (`01-conventions` 5절) | M1 공통 | — |
| T4.2 | DMAC 확장 (AWIDTH, PSEL, IO_PORT1, rdy, FLASH_CTRL) | MS3 | T4.1 |
| T4.3 | SoC 통합 (DMEM 제거, M2, M9, 배선) | MS3 | T4.2, T2.4, T3.5 |
| T4.4 | P03 regression testbench를 flash 주소로 수정, 통과 | MS3 | T4.3 |
| T4.5 | `tb_dmac_isp`: DMAC + flash + accel 부분 testbench | MS3 | T4.2, T2.4, T3.5 |
| T4.6 | `tb_soc_isp`: SoC 전체 + firmware hex로 HW_ISP end-to-end | MS3 | T4.3, T5.4 |
| T4.7 | 합성, 구현, timing (50 MHz), BRAM / DSP 사용량 보고, bitstream | MS3, MS4 | T4.3 |
| T4.8 | UART baud 변경 bitstream (E7), 수업 UART module의 높은 baud 동작 확인 | MS6 | T4.7 |

## Done when

- `tb_dmac_isp`: flash에 `samples.memh` 적재 → Accel ARM → DMAC page 전송 (PSEL = 1)에서 첫 page는 `TR_CYCLES` 늦게 시작, 같은 page 두 번째 전송은 지연 없이 1 word / clock, Accel SUM과 event가 expected와 같음. ROBUST는 page당 전송 3번 (tR은 첫 번째만), `BSUM`, `LSUM`, c*도 expected와 같음
- `tb_soc_isp`: firmware가 HW_ISP DETECT를 실행하고 testbench가 UART로 받은 EVENTS / END가 expected와 같음 (npages = 1과 4, FIXED / ADAPTIVE / ROBUST). **HW_ISP end-to-end 검증의 책임은 P4** (P5 T5.4는 이 test의 입력인 firmware를 제공)
- P03 regression (`tb/mine`의 sorter / DMA test) 통과
- 50 MHz timing met, BRAM / DSP 사용량을 `hw/REPORT.md`에 기록
- board에서 P03 sorter 예제와 HW_ISP DETECT (STAT, k = 4)가 동작
