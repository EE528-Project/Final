# hw/REPORT.md — P4 T4.7 보고 (합성, timing, 자원) + 측정값

> 상태 (2026-11-11): RTL / simulation 완료. **Vivado 숫자는 아직 없음** (이 작업 환경에 Vivado가 없다). `hw/vivado/build.tcl`을 돌린 뒤 3절 표를 채운다.

## 1. 설계 요약

| 항목 | 값 |
|---|---|
| Board / part | Arty A7-100T, `xc7a100tcsg324-1` |
| Clock | 100 MHz → PLL (DIVCLK 4, MULT 34, DIV 17) → **50 MHz** CPU / bus, 단일 domain |
| Wait state | `core_ce = HREADY` (core 전체 clock enable, `README.md` 3절, Q6) |
| 새 slave | M2 `isp_accel` (P3), M9 `flash_emu` (P2) |

## 2. 자원 예상

flash 256 KB와 main memory 64 KB가 BRAM의 대부분이다.

| Block | BRAM (RAMB36) | DSP48E1 | 근거 |
|---|---|---|---|
| `flash_emu` 64K × 32, true dual-port, byte write | 64 | 0 | 256 KB / 4 KB per RAMB36 (UG901 byte-write TDP template) |
| main memory 16K × 32 (`SYNC_RAM_DP_WBE`) | 16 | 0 | 64 KB |
| BIOS (`bios_mem_print`, 2K × 32 ROM) | 2 | 0 | P03과 같음 |
| `isp_accel` (2 lane × 16 tap) | 0 | 32 | P3 문서 (16 × 16 bit 곱 32개) |
| core netlist | 0 | 4 | float multiplier (P03과 같음) |
| **합계 (예상)** | **82 / 135** | **36 / 240** | |

Yosys 0.33 `synth_xilinx -family xc7 -flatten` 추정 (새 block만, 각 block을 top으로 따로 합성, Vivado와 다를 수 있음). LUT = LUT1–LUT6 + INV 합. Vivado를 돌리면 `hw/vivado/reports/utilization_hier.rpt` 값으로 바꾼다.

| Block | LUT | LUTRAM | FF | RAMB36 | DSP48E1 | 비고 |
|---|---|---|---|---|---|---|
| `flash_emu` (P2) | 165 | 0 | 148 | **64** | 0 | mem이 RAMB36E1 64개로 추론됨 (P2 Done when 조건) |
| `isp_accel` (P3) | 1,204 | 68 (RAM64M 17) | 1,095 | 0 | **32** | event FIFO가 distributed RAM, delay line은 FF |
| `DMAC` (P4) | 186 | 0 | 148 | 0 | 0 | |

- Arty A7-100T 전체: LUT 63,400, FF 126,800, RAMB36 135, DSP 240. 새 block 합은 LUT 약 1,550 (2.5 %), FF 약 1,390 (1.1 %)
- yosys 실행 방법: `read_verilog -I isp <file>; synth_xilinx -family xc7 -top <module> -flatten; stat` (flash_emu는 초기화 loop가 커서 `initial` 블록을 뺀 사본으로 돌렸다. 초기화는 BRAM INIT 값이라 자원에 영향 없음)

## 3. Vivado 결과 (채울 것)

| 항목 | 값 | 확인 |
|---|---|---|
| WNS (50 MHz, 20 ns) | | `timing_summary.rpt` |
| WHS | | |
| LUT / FF | | `utilization.rpt` |
| RAMB36 / RAMB18 | | |
| DSP48E1 | | |
| BRAM으로 추론된 `flash_emu` mem (P2 Done when) | | `utilization_hier.rpt`에서 `u_flash`의 RAMB36 = 64 |

timing에서 볼 곳:
- `core_ce` (= `HREADYS`) → core FF의 CE (약 1,250개), register file WE, BRAM ENB: fanout이 크다. 경로 자체는 짧다 (flash `ahb_wait == 0` → interconnect AND / OR)
- `isp_accel` S1 (16 × 16 곱) → S2 합: DSP 안에서 끝나야 한다
- P03 core 내부 경로는 P03과 같다 (CE 추가만)

## 4. Simulation에서 잰 값 (실제 core netlist, Verilator)

| 측정 | 값 | 출처 |
|---|---|---|
| flash AHB 새 page 첫 load | 2,502 cycle (tR 2,500 + load 2) | `hw/sw/soc_selftest.c` T3 |
| 열린 page load | 2 cycle | 같음 |
| DMA 첫 word (새 page) | EN 쓰기 + 2,502 clock, 같은 page 두 번째 전송은 1,024 clock 연속 | `tb_dmac_isp` |
| HW_ISP ADAPTIVE / page | ≈ 4,810 cycle | `tb_soc_isp` (END t_dev − t_tx) |
| HW_ISP FIXED / page | ≈ 3,720 cycle | 같음 |
| SW_ISP / page | ≈ 300,000 cycle (≈ 146 cycle / sample) | 같음 |
| P03 sorter + DMA (flash, cold / warm) | 0xA29 / 0x64 cycle | `hw/sw/p03_dmasort.c` |
| P03 bubble / bitonic (CPU) | 0x530 / 0xF9 cycle | 같음 |

- HW_ISP / page의 식 (`02-algorithm` 7.2): T_proc,HW ≈ npages · (TR + passes · PAGE_WORDS + c_fw) / CPU_HZ. TR = 2,500 (tR clock 수), passes = 2 (ADAPTIVE) 또는 1 (FIXED), PAGE_WORDS = 1,024, CPU_HZ = 50 MHz. 위 값에서 c_fw (page당 driver cycle) ≈ 260 (ADAPTIVE), ≈ 200 (FIXED)
- SW_ISP와 HW_ISP의 page 처리 시간 비 ≈ 62배 (ADAPTIVE)

## 5. P4 Done when 상태

| 항목 | 상태 |
|---|---|
| `tb_dmac_isp` (첫 page TR 늦게, 두 번째 1 word/clock, SUM / event = expected) | PASS (16 설정) |
| `tb_soc_isp` (firmware HW_ISP, EVENTS / END = expected, npages 1, 4) | PASS (+ SW_ISP, HOST, ERR 전부) |
| P03 regression (`tb/mine`) | PASS (`run_p03.sh`, `hw/sw/p03_dmasort.c` on SoC sim) |
| 50 MHz timing, BRAM / DSP 기록 | Vivado 필요 (3절) |
| board: P03 sorter 예제, HW_ISP DETECT (STAT, k = 4) | board 필요 (`README.md` 8절 순서) |

## 6. T4.8 준비: BIOS 적재와 baud (simulation)

`tb_soc_bios` (진짜 BIOS, `TEST_BIOS` = 0)로 `p03_dmasort` (699 word)를 UART로 적재했다. host 쪽은 PC처럼 글자를 쉬지 않고 보낸다.

| baud | word 사이 pause 없음 | word마다 한 글자 시간 pause |
|---|---|---|
| 115200 | 글자 손실 (BIOS가 data를 더 기다림) | LOAD OK + RESULT: PASS |
| 230400 | 글자 손실 | (확인 안 함) |
| 460800 | 글자 손실 | (확인 안 함) |
| 921600 | 글자 손실 (약 20글자에 1개) | LOAD OK + RESULT: PASS |

- 원인: BIOS는 모든 글자를 echo하고, 수업 UART transmitter는 frame이 끝나야 다음 byte를 받는다. 그래서 echo가 line rate보다 조금씩 늦어지고 (글자마다 BIOS 처리 시간 + word마다 hex 변환), 수신 buffer (1 byte + shift register)를 넘는다
- 대응: `fw/tools/load_hex.py`가 word마다 0.5 ms (+ 전송 시간) 쉬고, echo를 보낸 data와 비교한다. firmware가 돌기 시작한 뒤의 I1 통신은 echo가 없어서 문제가 없다 (`tb_soc_isp`는 5 Mbaud, 한 글자 100 clock에서 통과)
- board에서 확인할 것: 각 baud bitstream에서 `load_hex.py --baud N`으로 적재, `exp E7 --baud N` (안의 `load`가 WRITE / READ 64 page 확인)

### 6.1 UART receiver와 PC의 bit rate (2026-11-12 board, Q9)

PC 쪽 USB UART (Arty의 FT2232H, 3 MHz / 1/8 단위 divisor)와 FPGA (50 MHz / 정수 clock 수)의 실제 bit rate는 조금 다르다.

| 설정 baud | FPGA (clock / bit → baud) | FTDI (보통의 divisor → baud, 계산값) | PC가 |
|---|---|---|---|
| 115200 | 434 → 115,207 | 26 → 115,385 | 0.15 % 빠름 |
| 230400 | 217 → 230,415 | 13 → 230,769 | 0.15 % 빠름 |
| 460800 | 108 → 462,963 | 6.5 → 461,538 | 0.31 % 느림 |
| 921600 | 54 → 925,926 | 3.25 → 923,077 | 0.31 % 느림 |

- P03 receiver는 stop bit 끝에서 IDLE로 돌아갔으므로, PC가 빠른 115200 / 230400에서 붙어 오는 byte의 start bit를 놓쳤다 (`a5 01 00 00` → `a5 40 00`). 고친 receiver는 stop bit 가운데에서 IDLE로 가므로 어느 쪽이든 반 bit 여유가 있다
- simulation (`tb_soc_isp_pc`, 100 clk/bit): 고치기 전 `+PCPPM=2000`에서 첫 PING부터 같은 증상, 고친 뒤 +0.2 %, +2 %, -2 % 모두 PASS
- P03 bitstream (MS1)에서는 PC가 stop bit 2개를 보낸다 (`host/baseline/run2stop.py`, `fw/tools/load_hex.py`). PC → board 요청에만 영향이 있고 측정 시간에는 영향이 없다
