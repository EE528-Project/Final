# hw/ — P4 SoC 통합 (Team 16 In-Storage Detection SoC)

> Owner: LJH (P4). 기준: `SPEC/parts/P4-soc-integration.md`, `SPEC/interfaces/I2`–`I6`, `SPEC/03-architecture.md` 6절.
> 기반: LJH P03 FPGA project (bitonic sorter + DMA, 50 MHz, Arty A7-100T).

## 1. 한눈에

```
                       +--------------------------------------------+
  UART 115200 <------> | RISC-V core (P03 netlist + CE)  <-- core_ce = HREADY
  (host, I1)           |   I-fetch: main mem port 1 / BIOS port A   |
                       |   D-bus  : AHB master bridge               |
                       +---------------------+----------------------+
                                             | AHB (core = only master)
     +-------------+-------------+-----------+-----------+-------------+-------------+
     |             |             |           |           |             |             |
   M1 MEM       M3 BIOS      M4 CNT/M5 UART  M6 SORTER   M7 DMA CSR    M2 ACCEL CSR  M9 FLASH AHB
   0x1000_0000  0x4000_0000  0x8000_0010/00  0x8000_0100 0x8000_0200   0x8000_0300   0x2000_0000
   64 KB                                         ^          |   |  |        ^             ^
                                                 |  IO_PORT0|   |  |IO_PORT1|  (I5)       |
                                                 +----------+   |  +--------+             |
                                                                |  memory port (I4, rdy)   |
                                                                +--------------------------+
                                                                    flash DMA port
```

| Slave | Base | 크기 | 비고 |
|---|---|---|---|
| M1 main memory | `ADDR_MEM` 0x1000_0000 | 64 KB | P03 그대로 (code + data + stack) |
| M3 BIOS | 0x4000_0000 | 8 KB | P03 그대로 |
| M5 UART | `ADDR_UART` 0x8000_0000 | 16 B | **읽기는 HTRANS로 거름** (아래 2절) |
| M4 cycle counter | `ADDR_CNT` 0x8000_0010 | 16 B | P03 그대로 (read +0, reset +4) |
| M6 bitonic sorter | `ADDR_SORTER` 0x8000_0100 | 256 B | DMA 주소 = register word index |
| M7 DMA CSR | `ADDR_DMA` 0x8000_0200 | 256 B | I3 (PSEL, FLASH_CTRL 추가) |
| M2 ISP accel CSR | `ADDR_ACCEL` 0x8000_0300 | 256 B | I2 (P3 `isp_accel`) |
| M9 flash emulator | `ADDR_FLASH` 0x2000_0000 | 256 KB | I6 (P2 `flash_emu`) |
| ~~M8 DMEM~~ | | | 제거, `ENABLE_M8 = 0` → 맵 밖 주소는 M0 (HRDATA 0) |

## 2. P03에서 바뀐 것

| 파일 (`RTL_DIR` 기준) | 변경 | SPEC |
|---|---|---|
| `DMAController.v` | AWIDTH 8 → 16, SRC / DST = byte address (bits[17:2] 사용), REG0 bit2 `PSEL`, memory port `I_DMEM_RDY` (받아들여지지 않은 요청은 같은 address로 반복, 쓰기는 받아들여진 읽기의 다음 clock), `FLASH_CTRL` (0x10) → `O_FLASH_CLOSE` 1-clock pulse, 선택되지 않은 port `EN = 0` | I3, I4, I5 |
| `riscv_core/RVCORE_TOP_AHB.v` | DMEM 제거, M2 = `isp_accel`, M9 = `flash_emu`, interconnect 입력 (`HREADYOUTM2/M9`, `HRDATAM2/M9`) 연결, DMAC ↔ flash / sorter / accel 배선, **wait-state 지원 (`core_ce`)**, `MEM_HEX` (simulation용 image) | P4 변경 목록, Q6 |
| `riscv_core/RISCV_TOP_netlist_ce.v` | 원래 netlist + clock enable port `CE` (`hw/scripts/add_core_ce.py`가 생성, 직접 고치지 않음) | Q6 |
| `AHB_master_wrapper.v` | `HWDATA` register enable = `HREADY` (wait 중 write data 유지) | Q6 |
| `bitonic_sorter_ahb.v` | DMA 주소 = register word index (`[5:0]`, REG2..REG17 = element 0..15). DST `0x8000_0108` → word `0x0042` → index 2 | P4 "sorter DMA 주소" |
| `uart_AHB.v` | 읽기는 `HTRANS[1]`일 때만 (쓰기는 그대로). core는 모든 명령의 ALU 결과를 HADDR에 내므로, ALU 값이 우연히 0x8000_0004이면 수신 byte 하나가 사라질 수 있었다. 중복 정의된 `module DFF` 삭제 (`DFF.v`에 있음) | 01-conv 5 |
| `uart_receiver.v` | stop bit **가운데**에서 (sample 직후) IDLE로 돌아간다 (전에는 stop bit 끝에서). board의 USB UART (FTDI 115,385 baud)가 FPGA (115,207)보다 조금 빨라서, byte가 붙어 오면 다음 start bit가 stop bit 끝 전에 시작했고, IDLE에서만 보는 start edge를 놓쳐 byte가 깨졌다 (2026-11-12 board: PING `a5 01 00 00` → `a5 40 00`). test: `tb_soc_isp +PCPPM` | Q9 |
| `CUSTOM_COUNTER.v` | P03 동작 그대로, FSM의 latch / 다중 구동 (`HREADYOUT`, `HRESP`) 정리 | — |
| `FPGA_TOP.v` | `BAUD_RATE` 기본값 = `ISP_UART_BAUD_DEFAULT` (variant는 generic으로) | T4.8 |

`isp/flash_emu.v` (P2), `isp/isp_accel.v` (P3), `isp/isp_defs.vh` (P1 생성)는 고치지 않았다.

## 3. Wait-state 지원 (T4.1 결과, `SPEC/QUESTIONS.md` Q6)

P03 core에는 stall 입력이 없고 master bridge는 `HREADY`를 무시한다. 실제 core로 확인하면 flash가 `HREADYOUT = 0` (tR, 2500 clock)을 내는 동안 core가 계속 실행되어 bus 요청이 사라지고 틀린 값을 읽는다 (`sw`/`lw` 4번에서 bus 요청 19,494개 손실). 그래서 core의 pipeline state를 모두 같은 enable로 묶었다.

```
  core_ce = HREADY (interconnect HREADYS)

  core netlist  : every FDRE / SRL16E CE, DSP48E1 CEP  <- core_ce   (RISCV_TOP_netlist_ce.v)
  register files: WE = RF_WE & core_ce, CRF_WE & core_ce
  I-fetch       : main memory port 1 en, BIOS port A ena, FF_IMEM EN  <- core_ce
  master bridge : HWDATA register EN <- HREADY

  clk       _|~|_|~|_|~|_|~|_|~|_|~|_
  HREADY    ~~~~~~|___________|~~~~~~~      (flash: tR or 1-clock write/read clash)
  core      step  |  frozen   | step        (= the edges in the gap never happened)
```

- 동기식 clock enable이라 clock 구조 (PLL → BUFG)는 P03과 같다. `CORE_STALL = 0` parameter로 P03 동작 (wait 무시)을 다시 볼 수 있다 (T4.1 실험용)
- `RISCV_TOP_netlist_ce.v`는 `python3 hw/scripts/add_core_ce.py`로 다시 만든다. 스크립트는 다른 sequential primitive가 없는지, CE가 모두 상수 1이었는지 검사하고, CE 외에는 아무것도 바꾸지 않는다

## 4. Core bug: jump 뒤 "multiply shadow" (`SPEC/QUESTIONS.md` Q7)

taken branch / `jal` / `jalr` 바로 다음 word가 core에서 곱셈으로 decode되면 (opcode와 무관하게 `bits[31:25] = 0000001`, `bits[14:12] = 000/001`) 그 jump가 사라진다. 원래 P03 SoC에서도 같다. 모든 firmware는 `fw/tools/fix_mul_shadow.py` + `fw/tools/check_image.py` flow로 build해야 한다 (자세히는 `fw/README.md`).

## 5. 폴더

```
 hw/
   README.md, REPORT.md                 this guide, T4.7 report
   EPIC_RV_FPGA/EPIC_RV_FPGA.srcs/sources_1/imports/src/     = RTL_DIR (P03 layout)
     FPGA_TOP.v, AHB_*_wrapper.v, DMAController.v, uart*.v, DFF.v, CUSTOM_COUNTER.v,
     bitonic_sorter*.v, riscv_core/ (RVCORE_TOP_AHB.v, RISCV_TOP_netlist[_ce].v, interconnect),
     memories/, io_circuits/, isp/ (flash_emu.v P2, isp_accel.v P3, isp_defs.vh P1)
   constraints/Arty-A7-100.xdc
   vivado/      create_project.tcl, build.tcl, sources.tcl
   scripts/     add_core_ce.py
   tb/mine/     tb_DMAC.v, tb_DMA_AHB.v (P03 regression, flash), tb_soc_console.v, run_p03.sh
   tb/isp/      tb_flash_emu.v (P2), tb_isp_accel.v (P3), tb_dmac_isp.v, tb_soc_isp.v (P4), run_*.sh
   sim/verilator/  build.sh, run.sh, prims_vl.v, dsp48e1_stub.v   (SoC-level tests)
   sw/          on-target test programs: p03_dmasort.c, soc_selftest.c, Makefile
```

## 6. Vivado project 만들기 (Vivado 2024.2)

```
 cd <repo>/hw/vivado
 vivado -mode batch -source create_project.tcl      # -> hw/vivado/EPIC_RV_FPGA_final/EPIC_RV_FPGA_final.xpr
 vivado -mode batch -source create_project.tcl -tclargs D:/work/isd_proj   # project 위치 지정
 vivado EPIC_RV_FPGA_final/EPIC_RV_FPGA_final.xpr   # GUI: Generate Bitstream
 # 또는 한 번에 (reports 포함):
 vivado -mode batch -source build.tcl               # 115200 baud
 vivado -mode batch -source build.tcl -tclargs baud 921600     # T4.8 / E7 variant
```

- part `xc7a100tcsg324-1`, top `FPGA_TOP`, include dir `RTL_DIR/isp` (`isp_defs.vh`)
- source는 복사하지 않고 그 자리에서 쓴다 (RTL을 고치면 그대로 반영)
- 원래 `RISCV_TOP_netlist.v`는 project에 넣지 않는다 (`_ce` 버전만)
- XDC: `SWITCHES[1]` = `TEST_BIOS`. board에서는 **0** (진짜 BIOS). P03에서 쓰던 XDC가 있으면 port 이름이 같으므로 그대로 써도 된다
- `build.tcl`은 `hw/vivado/reports/` (utilization, timing)와 `FPGA_TOP_baud<baud>.bit`를 만든다 → `hw/REPORT.md`에 옮긴다. project가 없으면 먼저 만든다
- GUI만 쓸 때: Vivado 시작 화면의 Tcl Console에서 `cd <repo>/hw/vivado` → `source create_project.tcl`
- 이 환경에는 Vivado가 없어서, Tcl script는 Vivado 명령 stub으로 dry-run만 했다 (모든 file 경로 존재, argument 형태). 처음 실행할 때 Tcl Console의 error / critical warning을 확인한다

## 7. Test

먼저 vector와 firmware를 만든다.

```
 cd host && python -m isp.gen && python -m isp.golden --all && cd ..
 make -C fw/isp_fw && make -C fw/baseline_sw && make -C hw/sw      # RISC-V toolchain (CROSS=...)
```

| Test | 명령 (repo root) | 내용 | 결과 (이 환경) |
|---|---|---|---|
| P2 flash | `bash hw/tb/isp/run_tb_flash_emu.sh` | P2 Done when | 18 / 18 PASS |
| P3 accel | `bash hw/tb/isp/run_tb_isp_accel.sh` | P3 Done when (+ ROBUST, T3.6: BSUM, LSUM, cand, events, LOC_* rules) | 56 / 56 PASS (ROBUST 24) |
| **T4.4** P03 regression | `bash hw/tb/mine/run_p03.sh` | DMAC unit (tR, rdy, PSEL, FLASH_CTRL, random rdy), AHB sorter + DMA on flash | PASS |
| **T4.5** DMAC + flash + accel | `bash hw/tb/isp/run_tb_dmac_isp.sh` | 첫 page TR_CYCLES 늦게 시작, 두 번째 (ROBUST는 세 번째도) 전송 1 word/clock, SUM / event / DROP = expected. ROBUST: BSUM, LSUM, cand | 22 / 22 PASS (ROBUST 6) |
| **T4.6** SoC end-to-end | `bash hw/sim/verilator/build.sh && bash hw/sim/verilator/run.sh` | 실제 core + firmware, UART로 I1: HW_ISP npages 1, 4 (FIXED, ADAPTIVE, ROBUST) (+ SW_ISP 세 mode, HOST, WRITE/READ, 모든 ERR), T5.0 baseline, `hw/sw` 두 program | ALL PASS |
| board 전 확인 | `hw/sw/build/soc_selftest.hex` | tR, close_pages, DMA, CSR, HW_ISP == SW_ISP (FIXED, ADAPTIVE, ROBUST = T8d. V9 register가 없는 옛 bitstream이면 T8d만 SKIP) | RESULT: PASS (sim) |
| ROBUST (V9, `SPEC/02-algorithm.md` 3.5, Q13) | `tb_soc_isp` 기본 set에 HW_ISP ROBUST (k = 2 1 page, k = 4 4 pages). `+V9=1`: quick run에도 SW_ISP ROBUST와 HW_ISP ROBUST K = 1 drop (`+FULL`에는 포함) | expected (Golden)와 bit-exact. DETECT mode 오류 검사는 mode 3과 "ROBUST K 0" | PASS (STAT, NONSTAT) |
| PC UART가 조금 빠름 / 느림 | `run.sh`의 `tb_soc_isp_pc` (500 kbaud = 100 clk/bit, `+PCPPM=2000` / `-20000`) | PC 쪽 bit 시간이 0.2 % 짧거나 2 % 길고 byte가 붙어서 온다 (board의 FTDI 상황). 고치기 전 receiver는 PING부터 `a5 40 00`으로 깨져 timeout (board와 같은 증상), 고친 뒤 PASS | ALL PASS (+2 %, +FULL도 PASS) |
| board 경로 (BIOS) | `run.sh`의 마지막 test (`tb_soc_bios`) | 진짜 BIOS (`TEST_BIOS` = 0)가 921600 baud UART로 `p03_dmasort`를 받아 memory 비교 후 실행 | LOAD OK, RESULT: PASS |

- `tb_soc_isp` plusargs: `+VDIR=vectors +SET=STAT +TAUF=1109 [+FULL=1] [+V9=1] [+HEX=...] [+BASELINE=1] [+DBG=1] [+TRACE=<cycle>]`
- P3 / P4 bench의 ROBUST 한 run: `bash hw/tb/isp/run_tb_isp_accel.sh one STAT 2 1283 64`, `bash hw/tb/isp/run_tb_dmac_isp.sh one STAT 2 1283 4` (MODE 2 = ROBUST). xsim에서는 `+MODE=2 +P=1283 +NPAGES=4`
- xsim: `create_project.tcl`이 sim top = `tb_soc_isp`, plusarg (absolute path)를 넣어 둔다 (`+HEX` = `fw/isp_fw/build/isp_fw.hex`이므로 firmware를 먼저 build). 실제 core netlist (unisim primitive)를 simulation하므로 Verilator보다 느리다 (Done when set = 292,707 cycle (HW_ISP ROBUST 포함), Verilator 약 8초). 다른 testbench는 Simulation Sources에서 top을 바꿔서 돌린다
- testbench reset은 200 ns 이상 유지한다 (xsim `glbl` GSR 100 ns 동안 core FDRE가 멈춰 있으므로)
- Verilator flow는 core netlist를 yosys로 한 번 flatten해서 쓴다 (`prims_vl.v` = Xilinx primitive의 간단한 model)
- 확인에 쓴 tool: Icarus Verilog 12.0, Verilator 5.020, Yosys 0.33, xPack `riscv-none-embed-gcc` 8.3.0-2.3, Python 3.13. 전체 SoC flow (`build.sh` + `run.sh`) 약 6분

## 8. Board 순서 (bring-up)

BIOS (prompt `epic> `)의 명령은 4개다 (`bios_mem.v`에서 읽음): `file <hex addr> <10진 byte 수>` (뒤에 word마다 hex 8글자), `j <hex addr>` (jump), `p <hex addr>` (word 읽기), `i <hex data> <hex addr>` (word 쓰기). BIOS는 받은 글자를 모두 echo한다.

- **BIOS는 쉬지 않고 들어오는 글자를 따라가지 못한다.** echo가 line rate로 나가므로 word마다 생기는 처리 시간이 쌓이고, 115200 / 230400 / 460800 / 921600 모두 글자를 잃는다 (`tb_soc_bios`, `--word-gap-ms 0`). word 사이에 한 글자 시간만 쉬어도 정상 적재된다 (921600, 115200에서 확인)
- 그래서 `fw/tools/load_hex.py`는 word마다 0.5 ms 쉬고, BIOS echo를 보낸 data와 비교해 잃은 글자를 알려 준다. 수업 loader script도 115200에서 동작했으므로 pacing이 들어 있을 것이다

```
 python fw/tools/load_hex.py --port COMx hw/sw/build/soc_selftest.hex --run --monitor 20
 python fw/tools/load_hex.py --port COMx fw/isp_fw/build/isp_fw.hex --run     (--baud = bitstream)
```

1. bitstream program → SW1 아래 (`TEST_BIOS` = 0) → terminal 115200 8N1 → BTN0 → `epic>`
2. `hw/sw/build/soc_selftest.hex` 적재 → `j 10000000` → `RESULT: PASS` (flash 56–63 page를 덮어쓴다)
3. `hw/sw/build/p03_dmasort.hex` → P03 화면과 같은 출력 + `RESULT: PASS` (DMA는 flash tR 때문에 cold 0xA29 cycle, warm 0x64 cycle)
4. `fw/isp_fw/build/isp_fw.hex` → `j 10000000` → terminal을 닫고 host에서
   `python -m isp.run load --port COMx --set STAT` → `python -m isp.run detect --port COMx --set STAT --exec HW --mode ADAPTIVE --k 4` (bitexact = 1). firmware를 다시 시작할 때마다 `load`를 다시 한다 (coefficient가 reset으로 지워짐)
5. (MS1) P03 bitstream + `fw/baseline_sw/build/baseline_sw.hex` → `cd host` → `python baseline/run2stop.py exp E1 --port COMx --no-load`. P03 bitstream은 receiver가 고쳐지기 전이라 PC가 stop bit 2개를 보내야 한다 (`host/baseline/README.md`, Q9)

- PC 설정 한 번: 장치 관리자 → USB Serial Port (COMx) → Port Settings → 고급 → Latency Timer = 1 ms (기본 16 ms면 짧은 응답이 약 16–19 ms 늦게 도착해 SW_ISP / HW_ISP의 T_e2e가 커진다)
- 응답이 없거나 깨질 때: `python fw/tools/probe_uart.py --port COMx` (BIOS echo인지, byte가 깨지는지 바로 보인다)

## 9. 남은 것

- T4.7: Vivado에서 timing (50 MHz) / BRAM / DSP 숫자를 `hw/REPORT.md`에 채우기 (이 환경에 Vivado 없음, yosys 예상값은 이미 있음)
- xsim으로 `tb_soc_isp` 한 번 (Verilator / iverilog로만 확인함)
- T4.8: 230400 / 460800 / 921600 bitstream으로 PING / WRITE / READ 확인 (`exp E7 --baud N`의 `load`가 이 확인이다). firmware 적재는 `load_hex.py --baud N`
- `SPEC/QUESTIONS.md` Q6, Q7, Q8 팀 합의
