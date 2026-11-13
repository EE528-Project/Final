# QUESTIONS

> 구현 중 spec이 애매하거나 모순이면 **멈추고 여기에 적는다.** 답이 정해지면 spec을 고치고 `CHANGELOG.md`에 남긴 뒤 이 항목을 닫는다.

형식:

```
 ## Q<번호> (YYYY-MM-DD, P<n>, 작성자) [OPEN | CLOSED]
 - 문서/절:
 - 질문:
 - 제안:
 - 결정:
```

## Q1 (2026-11-11, P2 → P4, HJJ) [CLOSED]
- 문서/절: `01-conventions` 5절, I6
- 질문: P03 core는 store 다음 clock (data 단계)에 HTRANS = NONSEQ, HWRITE = 0으로 다음 명령의 ALU 결과를 주소로 낼 수 있다. 그 주소가 flash 범위면 5절 읽기 규칙상 진짜 읽기로 보여 page가 열리고 tR만큼 멈출 수 있다 (예: `sw t0,0(a0); addi a0,a0,4`)
- 제안: data는 정확하고 WRITE는 측정하지 않으므로 (A6) 동작 문제는 아니다. T4.1에서 실제 core로 이 경우를 확인하고, 문제가 되면 flash 쓰기 loop가 느린 것만 기록한다
- T4.1 확인 (2026-11-11, P4, LJH): 실제 core netlist simulation에서 store의 두 번째 clock은 **같은 address의 dummy read** (HTRANS = NONSEQ, HWRITE = 0)다. 그래서 AHB port가 닫힌 page에 처음 `sw`하면 그 dummy read가 page를 열고 tR (2500 clock)만큼 `HREADYOUT = 0`이 된다. 열린 page에서는 `sw`마다 1 clock wait (flash의 쓰기 데이터 단계 + 읽기 충돌 처리). Q6의 wait-state 지원을 넣은 SoC에서는 data가 정확하고 page당 첫 `sw`만 tR만큼 느리다 (제안대로). wait-state 지원이 없으면 이 경우에 뒤따르는 bus 접근이 사라진다 (Q6)
- 결정: (2026-11-12, HJJ + LJH) 제안대로. Q6의 wait-state SoC에서 data는 정확하고, 닫힌 page의 첫 `sw`만 tR, 열린 page의 `sw`는 1 clock wait. WRITE (A6)는 측정하지 않으므로 spec 변경 없음. 64 page 적재에 tR이 붙어도 약 3.2 ms로 UART 전송에 비해 무시할 수준

## Q2 (2026-11-11, P6 → P5/T6.0, HJJ) [CLOSED]
- 문서/절: experiments E1, P6 CSV 형식
- 질문: E1 (T5.0 / T6.0) CSV 형식이 정해져 있지 않다
- 제안: T6.0도 P6 공통 열 (`P6-host.md` CSV 형식)로 `results/E1_*.csv`를 쓴다. 그러면 `python -m isp.run exp E1`이 요약 (`E1_summary.csv`)과 MS1 그림을 바로 만든다. B_L = bytes_rx / (T_e2e − t_pc) (host 시계만)
- 결정: (2026-11-12, HJJ + LJH) T5.0 firmware (`fw/baseline_sw`)가 I1을 그대로 말하므로 T6.0은 P6 code `python -m isp.run exp E1 --no-load`로 한다 → `results/E1_i1fw.csv`, `E1_summary.csv`. P03 board는 PC 쪽 stop bit 2개가 필요하다 (Q9): `--stopbits 2`. LJH의 `host/baseline/run2stop.py`도 같은 일을 하며 그대로 둔다. `P6-host.md` T6.0 수정

## Q3 (2026-11-11, P6, HJJ) [CLOSED]
- 문서/절: I1, experiments E7, E10
- 질문: I1에 baud 변경 명령과 단계별 cycle 보고가 없다
- 결정: E7은 bitstream마다 baud 하나로 실행해 `E7_baud<baud>.csv`로 저장. E10은 END cycle을 tR = npages·TR, DMA = passes·PAGE_WORDS·npages, UART = t_tx, 나머지 = 계산 + FW로 나눈다. 단계별 counter가 꼭 필요해지면 I1 확장을 따로 제안

## Q4 (2026-11-11, P3, HJJ) [CLOSED]
- 문서/절: I2 1절 SUM vs 3절
- 질문: SUM은 "마지막으로 끝난 pass의 SUM"인데 3절은 ARM에서 0으로 만들고 누적한다
- 결정: 3절을 따른다. BUSY 중 읽으면 누적 중인 값. Firmware는 DONE 뒤에만 읽으므로 영향 없음

## Q5 (2026-11-11, P6, HJJ) [CLOSED]
- 문서/절: I1 5절 error 판정 순서
- 결정: WRITE에서 LEN 자체가 틀리면 (data < 4 byte, 4의 배수 아님) BAD_LEN, offset / 정렬 / 범위는 BAD_RANGE. DETECT는 exec → BAD_PARAM, 범위 → BAD_RANGE, mode / K / tau / coef → BAD_PARAM (마지막은 ISP exec만) 순서. P5도 이 순서를 따르면 P6 test (`fake_device.py`)와 같다

## Q6 (2026-11-11, P4, LJH) [CLOSED]
- 문서/절: `01-conventions` 5절 ("P4는 T4.1에서 P03 core가 `HREADYOUT = 0`일 때 멈추는지 확인"), I6, `03-architecture` 5절
- 질문: T4.1 결과 **P03 core는 `HREADYOUT = 0`에서 멈추지 않는다.** core netlist에 stall 입력이 없고, `AHB_master_wrapper`는 `HREADY`를 쓰지 않는다. 실제 core + flash로 simulation하면 (`sw`/`lw` flash 4번) `HREADY = 0`인 56,870 clock 동안 core가 계속 실행되어 bus 요청 19,494개가 사라지고 읽은 값이 틀린다. 그러면 I6 (새 page 읽기 = tR 동안 `HREADYOUT = 0`), `sw` 직후 `lw`의 1 clock wait, 03 5절 ("first access to page -> tR wait via HREADY")가 모두 성립하지 않는다
- 제안 (P4 파일 안에서 구현함, interface 변경 없음): SoC에 wait-state 지원을 넣는다. `core_ce = HREADY`로
  - core의 모든 state element에 clock enable: `hw/scripts/add_core_ce.py`가 `RISCV_TOP_netlist.v`에서 `RISCV_TOP_netlist_ce.v`를 만든다 (FDRE 1194개, SRL16E 14개의 `CE`, DSP48E1 4개의 `CEP`를 상수 1 → `CE` port. 다른 변경 없음, 스크립트가 검사)
  - register file 쓰기 (`RF_WE & core_ce`), instruction fetch 경로 (main memory port 1 `en`, BIOS port A `ena`, `FF_IMEM`), master bridge의 `HWDATA` register도 같은 enable
  - 결과: wait state가 core에는 "clock edge가 없던 것"과 같다. 위 test가 정확한 값으로 끝나고 (`HREADY = 0` 5,002 clock = tR 2개 + `sw` wait 2개), P03 regression, `tb_soc_isp` (SW_ISP / HOST의 flash 읽기 tR 포함) 모두 통과. 동기식 enable이라 clock 구조는 P03과 같다
- 결정: (2026-11-12, HJJ + LJH) 제안 채택 (`core_ce = HREADY`). I6, I4, P2 변경 없음. 측정 시계는 영향 없음: cycle counter (`CLK_COUNTER`, M4)는 `core_ce`와 무관하게 매 clock 증가하므로 core가 tR 동안 멈춘 시간도 t_dev에 들어간다. `01` 5절의 T4.1 확인 항목을 결과로 바꿈

## Q7 (2026-11-11, P4/P5, LJH) [CLOSED]
- 문서/절: P5 (Firmware), P03 core netlist
- 질문: P03 core (원래 P03 SoC에서도 같음)에 **taken branch / `jal` / `jalr` 바로 다음 word가 곱셈으로 decode되면 그 jump가 무시되는** bug가 있다. core는 그 word를 opcode와 상관없이 `bits[31:25] = 0000001`이고 `bits[14:12] = 000/001`이면 multiply로 보고 multi-cycle stall을 시작하는데, 이때 앞의 jump가 사라지고 순서대로 실행이 이어진다. 해당 word 예: `mul`, `mulh`, `addi rd, rs, 32..63`, offset +32..+62의 `beq`/`bne`, offset 32..63의 `lb`/`lh`/`sb`/`sh`/`jalr`, 일부 `lui`/`auipc`. 같은 word가 jump 바로 뒤가 아닐 때는 정상 실행된다 (micro test로 확인). 처음 만든 firmware에서 DETECT의 parameter 검사 branch와 `send_events`의 함수 호출이 이 때문에 사라졌다
- 제안 (P5 build에 넣음): `fw/tools/fix_mul_shadow.py`가 compiler의 `.s`에서 모든 branch / jump / call / ret 뒤에 `nop`을 넣고 (offset은 link 때 정해지므로 전부), `fw/tools/check_image.py`가 최종 ELF에서 위 조건의 쌍이 하나라도 있으면 build를 실패시킨다. 비용은 not-taken branch에 1 cycle. 같은 검사기가 core에 없는 나눗셈 (`div`/`rem`)과 FPU 명령도 막는다. 모든 firmware (`fw/isp_fw`, `fw/baseline_sw`, `hw/sw`)가 이 flow로 build된다
- 결정: (2026-11-12, HJJ + LJH) 제안 채택. 모든 RISC-V firmware는 `fix_mul_shadow.py` + `check_image.py` flow로 build한다. 추가된 `nop`은 c_fw, c_sw에 포함되어 측정되므로 시간 model 식은 그대로. 보고서에 SW_ISP cycle에 이 비용이 들어 있다고 적는다 (HW_ISP와 SW_ISP가 같은 flow라 비교는 공정)

## Q8 (2026-11-11, P5, LJH) [CLOSED]
- 문서/절: P5 T5.0 ("STAT 앞부분 8 page (16 KB)", "raw 16 KB"), experiments E1, I8 2절 (npages = 8은 MS1 baseline)
- 질문: 8 page는 8 × 4096 byte = **32 KB**다 (16 KB는 4 page). 어느 쪽이 맞나
- 제안: I8의 expected 파일과 E1이 npages = 8을 쓰므로 8 page (32 KB, 16384 sample)로 구현했다. P03 main memory 64 KB에 code + 32 KB data + 17 KB buffer + stack이 들어간다. 16 KB라는 숫자만 고치면 된다
- 결정: (2026-11-12, HJJ + LJH) 8 page = 32 KB (16384 sample)가 맞다. `P5-firmware.md` T5.0, `P6-host.md` T6.0의 "16 KB"를 "32 KB"로 수정


## Q9 (2026-11-13, P4/P6, LJH) [CLOSED]
- 문서/절: I1 (UART 8N1, byte 사이 간격 규정 없음), P6 `proto.open_serial`, P03 `uart_receiver.v`
- 발견 (2026-11-12 board, P03 bitstream + `fw/baseline_sw`): PC가 request를 byte 사이 간격 없이 보내면 깨진다. PING `a5 01 00 00`이 `a5 40 00`으로 들어가 firmware가 `ERR BAD_LEN (op 0x40)`를 보냈고, E1의 DETECT에는 응답이 없었다. 천천히 (byte마다 20 ms) 보내면 정상
- 원인: P03 receiver는 stop bit가 **끝나야** IDLE로 돌아가고 start edge는 IDLE에서만 본다. board의 USB UART (FTDI 115,385 baud)가 FPGA (115,207)보다 0.15 % 빨라 다음 start bit가 그 전에 시작하므로 놓치고, byte 안의 다른 1 → 0 edge를 start로 잡는다. simulation은 PC 쪽이 FPGA와 같은 bit 시간이라 보이지 않았다
- 조치 (P4): final SoC의 `uart_receiver.v`는 stop bit 가운데에서 IDLE로 돌아간다. `tb_soc_isp +PCPPM` (PC가 0.2 % / 2 % 빠르거나 2 % 느림, byte가 붙어서 옴)로 확인: 고치기 전에는 board와 같은 `a5 40 00`, 고친 뒤 PASS. final SoC에서는 `python -m isp.run`을 그대로 8N1로 쓴다
- MS1 (P03 bitstream을 그대로 쓴다): E1 / E2는 PC가 stop bit 2개를 보내서 쟀다 (`host/baseline/run2stop.py`). PC → board 요청에만 영향이 있고, board → PC data와 측정 시간은 같다
- 제안: I1은 8N1 그대로. P6 `isp.run`에 `--stopbits` option을 두면 `run2stop.py` 없이 P03 board도 쓸 수 있다 (선택)
- 결정: (2026-11-13, HJJ + LJH) 제안 채택. I1은 8N1 그대로, final SoC는 고친 receiver로 `isp.run` 기본값 (stop bit 1개). P03 board (MS1, MS2 초안)는 `python -m isp.run ... --stopbits 2` (P6에 option 추가, `run2stop.py`와 같은 동작). PC → board 요청에만 영향이 있으므로 E1 / E2 측정값은 그대로 유효

## Q10 (2026-11-13, P1/P3/P5/실험 S1, HJJ) [OPEN — LJH 확인 필요]
- 문서/절: `00-claim-and-assumptions.md` (주장, A2–A4), `02-algorithm` (threshold), `experiments.md` S1, I2, P3, P5
- 배경: "합성 data에서만 되는 것 아니냐"에 답하려고 실제 data로 확인했다. 자료, script, 단계별 기록 (1–10차, 중간의 잘못된 판단과 정정 포함): `tmp/realdata/README.md` (repo 밖)
- 근본 원인: 지금 threshold (τ = k·√(π/2)·mean_page|y|)는 "잡음만의 y 분포가 평균 0, Gaussian, 흰 잡음이고 page마다 크기 하나만 다르다"를 가정한다. 실제 data의 실패 (기저선 / DC offset, page 안 크기 변화, 두꺼운 꼬리, 상관된 잡음, 목표 오염)는 모두 이 가정의 조각이 깨진 것이다. 처음엔 조각마다 따로 고쳤고 (V6, 진단으로 mode 켜기) 그것은 땜질이었다
- 일반 원리 (검출 이론의 불변성 원리): 판정 통계량을 잡음의 위치 / 크기에 불변으로 만들고, 남는 모양 (꼬리)은 한 번 보정한다. 위치를 얼마나 국소적으로 추정할지는 mode가 아니라 편향-분산 균형이므로, 정답 없이 잴 수 있는 기준 (잔차 최소)으로 page마다 고른다
- 제안 설계 V9 (새 mode, 지금 ADAPTIVE는 그대로):
  - pass 1: 128-sample block별 Σy (page당 16개)
  - firmware: 후보 위치 5개 = {0, page 중앙값, 512 / 256 / 128 block의 guard 이웃 중앙값 (자기 block 제외)}. 모두 128-block 합에서 계산 (나눗셈 없음, shift와 작은 정렬)
  - pass 2: 후보별 Σ|y − loc_c| 병렬 누적 (accumulator 5개) → 최소인 후보 선택 → τ = tau_from_sum (지금 식)
  - pass 3: y − loc > τ 로 detect
  - V0 (loc = 0)와 V6 (loc = 128 block)는 V9의 특수한 경우. 상수는 실제 data로 조정하지 않음. 비용: 열린 page pass 하나 추가 (+1,024 cycle ≈ 20 µs / page)
- 검증: 실제 data 10종, 한 프로토콜, 규칙 미리 고정 (`tmp/realdata/bench10.py`). 각 방식의 가장 좋은 k, 평균 F1. ORACLE_G = 정답으로 고른 최적 고정 τ (고정 방식의 상한)

  | data | ORACLE_G | V0 (지금) | V9 |
  |---|---|---|---|
  | ECG MIT-BIH 43 record (실제 심박) | 0.90 | 0.21 | 0.87 |
  | ECG + 실제 전극 잡음 SNR 24 … −6 dB | 0.57 | 0.00 | 0.56 |
  | Kepler 행성 transit, 보정 / 원시 | 0.47 / 0.06 | 0.43 / 0.00 | 0.43 / 0.06 |
  | 실제 잡음 + 주입 pulse: 생체 (NSTDB) | 0.81 | 0.75 | 0.89 |
  | 뇌파 (CHB-MIT) | 0.62 | 0.58 | 0.58 |
  | 지진파 (IRIS) | 0.94 | 0.59 | 0.90 |
  | 환경음 (ESC-50) | 0.86 | 0.83 | 0.87 |
  | 베어링 진동 (CWRU) | 0.93 | 0.90 | 0.91 |
  | 중력파 strain (LIGO) | 0.94 | 0.61 | 0.90 |

  - **V9는 10종 모두에서 V0, V6 이상** (손해 없음, mode 스위치 불필요). **고정 방식 상한과 차이 0.04 이내**, 잡음이 시간에 따라 변하는 2종은 상한을 넘음. data마다 F1이 다른 것은 대부분 물리 (상한 자체가 0.06–0.94)
  - 남는 여유: 진짜 국소 잡음을 아는 검출기 (주입 data에서만 가능) 대비 뇌파 0.58 vs 0.87 등. page 안의 짧은 잡음 burst와 목표는 크기 통계로 구분할 수 없다 (원리적 한계)
  - 예측: 흰 Gaussian 식은 실제 data 대부분에서 FP 수를 크게 틀린다. 같은 data의 앞 절반으로 1회 보정하면 뒤 절반을 대부분 0.9–1.1배로 맞힌다 (범위 0.76–1.63)
- 하드웨어 경로 smoke test (V6 / 음수 계수 / 실제 ECG vector): P3 RTL 35 run, firmware SW_ISP 204 run, SoC (실제 core + `isp_fw`) 6 set (ECG203 `+FULL` 4,512 check 포함) 모두 golden과 bit-exact
- 질문: 위 방향 (주장 조건 + V9 새 mode + 실제 data 10종 평가)으로 가도 되나
- 제안:
  - **바꾸지 않는다:** 지금 ADAPTIVE, 표준 계수, golden vector, MS1–MS6
  - **주장에 조건 (`00`):** k로 정하는 것은 "잡음이 만드는" false alarm 비율. 예측은 잡음이 Gaussian이면 식으로, 아니면 1회 꼬리 보정으로 (오차 범위 명시). 간섭 (ECG T파 등)과 page 안 짧은 burst는 범위 밖
  - **V9를 새 mode로 추가 (proposal 뒤):** P1 golden (HJJ), P3 accelerator + I2 CSR (block Σy, 후보 위치, 병렬 Σ|y − loc|, 비교) (HJJ), P5 firmware (후보 계산, pass 3개) (LJH), `02` 알고리즘 절 추가. 구현 전에 후보 수를 줄여도 (예: {0, 512, 128}) 결과가 같은지 확인해 하드웨어를 줄인다
  - **S1을 실제 data 10종 평가로:** script (`tmp/realdata/*.py`)를 repo (`host/realdata/` 제안)에 올릴지 함께 정한다
  - 일정: X1 (11/14)에는 조건이 붙은 주장 + "one rule, ten real data sets: within 0.04 F1 of the best fixed threshold chosen with ground truth" 한 줄. 설계 변경은 proposal (11/18) 뒤
- 결정:

## Q10 (2026-11-13, P4/P5/P6, LJH) [OPEN — HJJ와 결정 필요]
- 문서/절: P03 core, Q7, 조교 공지 2026-11-13 (core 수정본: `RISCV_TOP_netlist.v`, `RVCORE_TOP_AHB.v`의 `crf` (`ZERO_REG(1'b0)`, read의 zero mux 제거), `memory_models.v`, compiler `-march=rv32imf_zicsr -mabi=ilp32`)
- 확인한 것 (Verilator, 같은 firmware hex로 두 core를 비교):
  - jump: 조교 core는 Q7 pattern 4종 (`j`+`mul`, `beq`+`addi 40`, `jalr`+`mul`, `bne`+`mulh`)에서 jump를 지킨다. 현재 core는 4종 모두 jump를 잃는다. 즉 조교 수정은 Q7과 같은 bug의 hardware fix이고, 우리 firmware는 `fix_mul_shadow.py` + `check_image.py`로 이미 피하고 있다
  - 곱셈 (새로 찾음): 현재 core에서 `mul`은 381개 operand 쌍이 모두 맞지만 `mulh` 143개, `mulhsu` 285개, `mulhu` 355개가 틀린다. 조교 core는 모두 맞다. 우리 firmware image 4개 (`isp_fw`, `baseline_sw`, `soc_selftest`, `p03_dmasort`)에는 `mulh*`가 하나도 없어 결과에는 영향이 없다. 앞으로 생기지 않도록 `check_image.py`가 `mulh/mulhsu/mulhu`도 막는다 (gcc는 64-bit 곱과 상수 나눗셈에 이것을 쓴다)
  - FP (`crf`의 register 0): 우리 firmware는 rv32im이고 FP 명령이 0개라 해당 없다. 조교의 compiler option도 float을 쓰는 code용이다. 우리 rv32im image는 두 core 모두에서 그대로 돈다
  - 조교 core로 바꿔 SoC 전체 suite를 돌렸다 (`add_core_ce.py`를 자체 enable이 있는 FF 398개에 맞게 확장): 모두 PASS (STAT 4,103, NONSTAT 4,133, baseline 2,125 checks, `p03_dmasort`, `soc_selftest`, BIOS load). HW_ISP와 HOST cycle은 거의 같다 (HW_ISP 1 page 4,853 → 4,858)
  - 단 조교 core에서 SW_ISP는 1.55배 느리다: 4 pages t_proc 1,195,849 → 1,851,229 cycle, c_sw 약 146 → 226 cycle/sample. FIR의 곱셈이 느려진 것으로 보인다
- 제안: 이번 project는 현재 core를 유지한다 (정확성은 위 두 check로 보장되고, MS1의 c_sw와도 일관된다). 조교에게 "이미 우회한 팀도 교체가 필수인지" 묻는다. 필수라면 Step 9 실험 전에 바꾸고, SW_ISP 수치 (c_sw, E2 model)를 다시 잰다
- 결정:
