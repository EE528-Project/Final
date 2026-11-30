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

## Q10 (2026-11-13, P1/P3/P5/실험 S1, HJJ) [OPEN — LJH 동의, Q13 review 후 CLOSED]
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
- 결정: 방향에 LJH 동의 (2026-11-13): 주장 조건 (`00`), V9를 새 mode `ROBUST`로 추가 (지금 ADAPTIVE와 표준 설정은 그대로), S1 = 실제 data 10종, script는 `host/realdata/`로. **일정만 바꾼다:** V9 구현을 proposal (11/18) **전**으로 당긴다. HJJ가 구현 (P1 / P3 / P6 파일 포함)을 LJH에게 맡겼다 (2026-11-13). bit-exact 정의, interface, 구현 기록은 Q13. HJJ가 Q13을 review하면 CLOSED

## Q11 (2026-11-13, P4/P5, HJJ) [OPEN — 결론은 Q12를 따름]
- 관계: Q12와 같은 주제. 이 항목은 core 교체가 필수가 될 때 쓸 적용 방법 (`core_ce`와 부딪히는 곳, patch)으로 남긴다
- 문서/절: Q6 (`core_ce`, `hw/scripts/add_core_ce.py`), Q7 (`fix_mul_shadow.py`), P4 (`RVCORE_TOP_AHB.v`, `memory_models.v`, `RISCV_TOP_netlist.v`, `hw/sim/verilator/`), P5 (firmware `Makefile`의 `ARCH`)
- 배경: TA 공지 (2026-11-13). "JAL 같은 branch가 특정 조건에서 틀리고, FP / integer 곱셈이 특정 조건에서 틀린다"는 core bug를 고친 파일로 교체하고, compiler option을 `-march=rv32imf_zicsr -mabi=ilp32`로 바꾸라는 내용. 받은 `fix.zip`에는 `RISCV_TOP_netlist.v`, `memory_models.v`, `Core_FIX.pdf`가 있다. `RVCORE_TOP_AHB.v`는 파일이 없고 PDF에 바꿀 줄만 있다 (`crf`에 `ZERO_REG(1'b0)` 추가, `CRF_RD1/2` assign 두 줄을 `crd*_temp` 그대로로)
- 질문: TA 파일을 그대로 덮어쓰면 우리 P4 변경 (Q6)과 충돌한다. 어떻게 반영할까? scratch 복사본에서 확인한 내용:
  1. **PDF의 `crf` 코드를 그대로 붙이면 Q6이 깨진다.** PDF는 `.WE(CRF_WE)`, 우리는 `.WE(CRF_WE & core_ce)`. 실제로 바뀌는 것은 `ZERO_REG(1'b0)`와 assign 두 줄뿐이다. `crf`는 FP register file이고, `f0`는 `x0`와 달리 0으로 고정된 register가 아니다 (이전 코드는 `f0`를 읽으면 항상 0)
  2. **`memory_models.v`는 전체 교체해도 된다.** 바뀐 것은 TA 쪽뿐이다: `REG_FILE`이 `PipeReg` 기반으로 바뀌고 `ZERO_REG` parameter가 생겼다. `SYNC_RAM_SP_WBE`, `SYNC_RAM_DPDP_WBE`가 추가됐다. P4가 고친 부분은 이 파일에 없다
  3. **새 netlist에서 `add_core_ce.py`가 두 번 멈춘다**
     - (a) 새 primitive `MUXF7` (2:1 mux, 조합 회로). 등록만 하면 된다
     - (b) FDRE 398개의 `CE`가 상수 1이 아니다. FP unit 안에서 자기 enable을 쓴다 (`\fp_unit/EN0` 358, `D0` 32, `EN0` 8). Q6의 규칙 "모든 state element가 `core_ce = 0`이면 멈춘다"를 일반화하면, 상수 1인 `CE`는 `CE`로, 그 외는 `원래 enable & CE`로 바꾸면 된다 (`core_ce = 1`이면 원래 동작, 0이면 멈춤)
     - 그 밖에 FDRE 1194 → 1362, DSP48E1 4 → 0 (곱셈기가 DSP를 쓰지 않음. `dsp48e1_stub.v`는 무해), IBUF / OBUF / BUFG 없음
  4. **simulation 흐름:** netlist port 목록의 `.I_MEM_CSN(\<const0> )` (Verilog-2001 port expression)은 Vivado에서는 되지만 yosys가 읽지 못한다. `add_core_ce.py`에서 `output I_MEM_CSN; assign I_MEM_CSN = \<const0> ;`로 바꾸면 같은 회로다. `prims_vl.v`에 `MUXF7` model을 추가한다
  5. **결과** (위 1–4 + 교체 파일 2개 + firmware 3종을 `-march=rv32imf_zicsr -mabi=ilp32`로 다시 build, 기존 `fix_mul_shadow.py` flow 유지): `hw/sim/verilator/run.sh` 전체에서 `ALL SoC-LEVEL TESTS PASSED`
     - `tb_soc_isp` STAT / NONSTAT `+FULL`
     - PC UART +0.2 % / −2 %
     - T5.0 baseline
     - `p03_dmasort`, `soc_selftest`
     - real BIOS 921600 baud load
     - `check_image.py`도 세 image 모두 통과 (FP 명령 없음)
  6. **Q7 bug는 TA 수정으로 없어졌다.** `fix_mul_shadow.py` 없이 build한 `isp_fw` (`check_image.py`가 "jump + multiply-class" 쌍을 여러 개 검출)로 `tb_soc_isp` STAT quick을 돌렸다
     - 새 core: 402 checks 모두 PASS
     - 이전 core: 63 checks 중 49 errors로 FAIL
     - `nop` 비용은 HW_ISP t_proc 기준 약 0.4 % (ADAPTIVE 4 pages, 19,368 vs 19,289 cycles)
- 제안: Q12 결론에 동의한다 (이번 project는 현재 core 유지). 아래는 **교체가 필수가 될 때** 쓸 적용 방법이다. P4 / P5 파일이라 반영은 LJH가 하고, 1–3의 diff는 HJJ가 patch로 전달한다 (현재 main에 `git apply --check` 통과)
  1. `memory_models.v`, `RISCV_TOP_netlist.v`는 TA 파일로 교체한다. `RVCORE_TOP_AHB.v`의 `crf`는 `ZERO_REG(1'b0)`와 assign 두 줄만 바꾸고 `& core_ce`는 유지한다
  2. `add_core_ce.py`: `MUXF7`를 조합 회로로 등록하고, `CE` 규칙을 위 3(b)로 일반화하고, port expression을 변환한다. 다시 생성한 `RISCV_TOP_netlist_ce.v`를 commit한다 (repo에서 추적 중). Q6 결정의 숫자를 FDRE 1362, SRL16E 14, DSP48E1 0으로 갱신한다
  3. `prims_vl.v`에 `MUXF7`를 추가한다
  4. firmware compiler option은 바꾸지 않는다. 우리 image는 float code가 없는 rv32im이라 두 core에서 그대로 돈다 (Q12). 처음에 적은 "Makefile 3개를 `rv32imf_zicsr`로" 제안은 철회한다
  5. 교체하면 SW_ISP가 1.55배 느려지므로 (Q12) c_sw, E2 model, MS1 비교를 다시 잰다. `fix_mul_shadow.py` flow는 board에서 확인할 때까지 유지한다
  6. 교체 후 FPGA bitstream을 다시 만들고 board에서 MS1 (`--stopbits 2`)을 확인한다
- 보충 (HJJ): 질문의 5 (결과)에 SW_ISP가 1.55배 느려진 것 (4 pages t_proc 1,851,229)이 이미 있었는데, HW_ISP만 비교해서 놓쳤다. `mulh*` 오류도 확인하지 않았다. 둘 다 Q12에서 LJH가 찾았다
- 결정:

## Q12 (2026-11-13, P4/P5/P6, LJH) [OPEN — 조교 답변 대기]
- 번호: 처음에 Q10으로 추가됐는데 Q10 (V9)과 번호가 겹쳐 Q12로 바꿨다 (내용은 그대로). Q11과 같은 주제
- 문서/절: P03 core, Q7, 조교 공지 2026-11-13 (core 수정본: `RISCV_TOP_netlist.v`, `RVCORE_TOP_AHB.v`의 `crf` (`ZERO_REG(1'b0)`, read의 zero mux 제거), `memory_models.v`, compiler `-march=rv32imf_zicsr -mabi=ilp32`)
- 확인한 것 (Verilator, 같은 firmware hex로 두 core를 비교):
  - jump: 조교 core는 Q7 pattern 4종 (`j`+`mul`, `beq`+`addi 40`, `jalr`+`mul`, `bne`+`mulh`)에서 jump를 지킨다. 현재 core는 4종 모두 jump를 잃는다. 즉 조교 수정은 Q7과 같은 bug의 hardware fix이고, 우리 firmware는 `fix_mul_shadow.py` + `check_image.py`로 이미 피하고 있다
  - 곱셈 (새로 찾음): 현재 core에서 `mul`은 381개 operand 쌍이 모두 맞지만 `mulh` 143개, `mulhsu` 285개, `mulhu` 355개가 틀린다. 조교 core는 모두 맞다. 우리 firmware image 4개 (`isp_fw`, `baseline_sw`, `soc_selftest`, `p03_dmasort`)에는 `mulh*`가 하나도 없어 결과에는 영향이 없다. 앞으로 생기지 않도록 `check_image.py`가 `mulh/mulhsu/mulhu`도 막는다 (gcc는 64-bit 곱과 상수 나눗셈에 이것을 쓴다)
  - FP (`crf`의 register 0): 우리 firmware는 rv32im이고 FP 명령이 0개라 해당 없다. 조교의 compiler option도 float을 쓰는 code용이다. 우리 rv32im image는 두 core 모두에서 그대로 돈다
  - 조교 core로 바꿔 SoC 전체 suite를 돌렸다 (`add_core_ce.py`를 자체 enable이 있는 FF 398개에 맞게 확장): 모두 PASS (STAT 4,103, NONSTAT 4,133, baseline 2,125 checks, `p03_dmasort`, `soc_selftest`, BIOS load). HW_ISP와 HOST cycle은 거의 같다 (HW_ISP 1 page 4,853 → 4,858)
  - 단 조교 core에서 SW_ISP는 1.55배 느리다: 4 pages t_proc 1,195,849 → 1,851,229 cycle, c_sw 약 146 → 226 cycle/sample. FIR의 곱셈이 느려진 것으로 보인다
- 제안: 이번 project는 현재 core를 유지한다 (정확성은 위 두 check로 보장되고, MS1의 c_sw와도 일관된다). 조교에게 "이미 우회한 팀도 교체가 필수인지" 묻는다. 필수라면 Step 9 실험 전에 바꾸고, SW_ISP 수치 (c_sw, E2 model)를 다시 잰다
- HJJ 의견 (2026-11-13): 제안에 동의한다. 다시 확인한 것:
  - SW_ISP STAT ADAPTIVE 4 pages t_proc: 현재 core 1,195,849, 조교 core 1,851,229 cycle (같은 값)
  - 강화된 `check_image.py`로 image 4개 모두 통과
  - 원인은 Q11의 "DSP48E1 4 → 0"과 맞는다 (곱셈기가 DSP 대신 LUT logic이 되어 곱셈 cycle이 늘어난 것으로 보임)
- 결정:

## Q13 (2026-11-13, P1/P3/P4/P5/P6, LJH) [OPEN — HJJ review (PR `ljh-v9`)]
- 문서/절: Q10 (V9), `02-algorithm` 3.5 (새 절), 3.1, 3.3, 4.1, 5, 7.2, `01` 4.1a, `03` 4–5절, I1 3절 (DETECT mode), I2 (register 추가), I8 2–4절, `defs.py`, P1 / P3 / P4 / P5 / P6 task, `experiments.md` (E3–E5, E9, E10, S1)
- 배경: Q10 방향에 LJH가 동의했다 (Q10 결정). golden, firmware, RTL이 같은 결과를 내려면 Q10의 설명 (원리 수준)에서 아래 선택이 문서로 고정돼야 한다. HJJ의 Q10과 V6 정의 (b31a3d7: 이웃 b±1, b±2, page 안, 자기 block 제외, 4개 정렬)를 따라 하나씩 정했다. HJJ가 hw와 host 구현도 LJH에게 맡겨서 (2026-11-13) 전부 구현하고 spec에 반영했다. P1 / P3 / P6 파일과 interface를 바꿨으므로 PR에서 HJJ가 review한다
- 질문: 아래 정의와 interface가 `tmp/realdata/bench10.py`의 V9와 같은가? 다르면 어디를 고칠까?
- 정의 (`02` 3.5에 그대로):
  ```
  b(n)      = (n mod 2048) >> 7                       128-sample block of sample n, 16 per page
  B[b]      = sum of y over block b of page j          int32
  M_r[i]    = (B[r*i] + ... + B[r*i + r - 1]) >> (7 + log2 r)    r = 4, 2, 1 ; i = 0 .. 16/r - 1
  loc_r[i]  = med( M_r[i + e] for e in (-2, -1, +1, +2) if 0 <= i + e < 16/r )   (i itself: guard)
  P         = med( M_1[0 .. 15] )
  L_0[b] = 0   L_1[b] = P   L_2[b] = loc_4[b >> 2]   L_3[b] = loc_2[b >> 1]   L_4[b] = loc_1[b]
  S_c       = sum_{n in P(j)} | y[n] - L_c[b(n)] |   uint32 (< 2^27) ; S_0 = SUM_j
  c*        = the smallest c with S_c = min(S_0 .. S_4)
  tau_j     = tau_from_sum(S_c*, K)                  3.3 as is (m <= 65534, K*m < 2^32 in uint32)
  d[n]      = y[n] - L_c*[b(n)]                      4.1 with d in place of y (pos = first max of d, peak = d)
  med(v)    = sort v; odd count: the middle value; even count: (the two middle values summed) >> 1
  ```
- interface:
  - I1 3절: `mode` 2 = `ROBUST`. K는 ADAPTIVE와 같은 검사 (K ≥ 1). 응답 형식은 그대로
  - I2: **새 명령 없이 register만 추가**, 256-byte 창 안 (`WIDTH_M2` 그대로, P4 배선 변경 없음): `BSUM[b]` 0x80 + 4b (R), `LSUM[c]` 0xC0 + 4c (R, `LSUM[0]` = `SUM`), `LOC_IDX` 0xD4 (R/W, `LOC_DATA`마다 +1), `LOC_DATA` 0xD8 (W, bits[16:0]), `LOC_SEL` 0xDC (R/W, 0..4, RESET → 0). 모든 pass가 BSUM, LSUM을 계산하고, DETECT는 d = y − L_LOC_SEL로 비교한다. RESET이 `LOC_SEL = 0`으로 만들어 FIXED / ADAPTIVE firmware는 바뀌지 않는다
  - firmware 순서 (page 하나): `ARM_STATS` → `BSUM` 읽기 → 후보 계산 → `LOC_IDX = 0`, `LOC_DATA` 64번 → `ARM_STATS` → `LSUM` 읽기 → c*, τ → `LOC_SEL`, `TAU` → `ARM_DETECT` → POP. 열린 page라 tR은 pass 1에만 든다
  - 후보 규칙은 firmware와 golden에만 있다. 후보 수를 줄이거나 (Q10 마지막 항목) 규칙을 고쳐도 RTL은 그대로다
  - I8: `expected_ROBUST_K<K>_<S>_<N>.csv` (형식 같음, peak = d), `_pages.csv`에 `cand,s0,s1,s2,s3,s4` 열 (sum = S_c*), `_blocks.csv` (`page,b0..b15`). 표준 설정은 ADAPTIVE와 같은 k, npages. drop 확인용 ROBUST K = 1 (npages 1, 4)
  - `defs.py`: `MODE_ROBUST = 2`, `V9_BLK_LOG2 = 7`, `V9_NBLK = 16`, `V9_NCAND = 5`, `V9_NTAB = 64`, `ACCEL_BSUM0 = 0x80`, `ACCEL_LSUM0 = 0xC0`, `ACCEL_LOC_IDX = 0xD4`, `ACCEL_LOC_DATA = 0xD8`, `ACCEL_LOC_SEL = 0xDC`
- HJJ가 `bench10.py`와 대조할 것 (다르면 정의를 고치고 `python -m isp.golden --all`로 vector를 다시 만든다. RTL은 7번 말고는 영향 없음):
  1. 짝수 개의 중앙값 = 가운데 두 값의 합 >> 1 (floor). `np.median` (float 평균)과 다를 수 있다
  2. 이웃 = ±1, ±2, page 안. 512 / 256 / 128 모든 scale에 V6와 같은 규칙
  3. page 위치 = 128 block 평균 16개의 중앙값 (2048 sample의 중앙값이 아님)
  4. 큰 block의 평균 = 128 block 합을 먼저 더한 뒤 shift (평균의 평균이 아님)
  5. S가 같으면 작은 c (0 → page → 512 → 256 → 128 순서)
  6. peak = d (= y − L). y로 보고하려면 HW가 y도 따로 들고 있어야 한다
  7. 후보 수 축소 ({0, 512, 128} 등)는 firmware와 golden만 바꾸면 된다 (LOC table 칸을 안 쓰면 됨)
- 구현과 결과 (LJH, branch `ljh-v9`):
  - P1 `golden.py`: ROBUST 느린 구현 (02 5절 그대로) + 빠른 구현 (numpy), I8 파일. 먼저 만든 독립 구현 `fw/isp_fw/test_host/v9_ref.py`와 STAT / NONSTAT expected 168개 파일이 byte 단위로 같아서 `v9_ref.py`는 지웠다. test 추가: 표준 설정 전체 slow == fast, 손 계산 규칙, c* = 0 page의 τ = ADAPTIVE τ, 기저선 drift, ROBUST range. `pytest host/tests` 58 PASS
  - P3 `isp_accel.v`: BSUM (block 누적기 1개 + register 16), LSUM (뺄셈 + 절대값 8개, 누적기 4개), LOC table 4 × 16 × 17 bit, `LOC_IDX` / `LOC_DATA` / `LOC_SEL`. S3에서 그 word의 block과 L 5개를 register에 읽어 두고, S4는 d = y − L 뺄셈 하나만 더한다. 2 sample / clock, DONE latency 4 그대로. `tb_isp_accel` MODE 2 (testbench가 3.5 규칙을 Verilog로 따로 구현해 firmware 역할): `run_tb_isp_accel.sh` 56 / 56 PASS (ROBUST 24 run: k = 2 / 4 / 5 × 64 page, K = 1 drop, gap, misc. 기존 32 run 결과 그대로). RTL 결함 3개를 일부러 넣으면 (LOC_SEL 무시, LSUM 한 lane 누락, block 경계 틀림) 모두 FAIL
  - 자원 (yosys `synth_xilinx` 추정, `isp_accel`만): LUT 1,163 → 2,861, FF 1,095 → 2,966, DSP 32 그대로, LUTRAM 17 그대로. XC7A100T 대비 +2.7 % LUT, +1.5 % FF. Vivado 숫자는 Step 6 재실행으로 확정
  - P4: `tb_dmac_isp` ROBUST (page당 전송 3번, 두 번째와 세 번째는 tR 없이 1 word / clock) 22 / 22 PASS. `tb_soc_isp`는 HW_ISP ROBUST (k = 2 1 page, k = 4 4 page, K = 1 drop)를 기본으로 포함
  - P5: `isp_v9.c` (후보, 선택, SW와 HW 공용), SW_ISP / HW_ISP ROBUST, DETECT mode 2. `test_host` 128 run PASS (ROBUST 58: 표준 56 + K = 1 drop 2, page별 cand 포함). 임시 `v9_draft.h`는 지웠다 (상수는 `isp_defs.h`)
  - P6: `--mode ROBUST`, E3 (ROBUST 표준 설정 + drop vector), E4 (ROBUST k = 4), E5 `--mode ROBUST` (`E5_k_sweep_ROBUST.csv`), E9 / E10 (ROBUST 행), `exp S1` (board 없이 Golden, `--port`면 HW_ISP), `plots S1`, fake device. ROBUST의 c_sw, c_fw는 ADAPTIVE / FIXED fit과 따로 잡는다
  - 실제 core SoC (Verilator, real core + `isp_fw` + V9 accelerator): HW_ISP ROBUST bit-exact. t_proc (4 pages, STAT): FIXED 14,994, ADAPTIVE 19,378, ROBUST 34,659 cycle → page당 3,749 / 4,845 / 8,665. ROBUST − ADAPTIVE = pass 1개 1,024 + firmware 약 2,800 (BSUM 16 read, 후보 계산, LOC 64 write, LSUM 5 read). page당 UART 시간 (HOST 4 KB ≈ 355 ms)에 비하면 0.1 % 아래
  - detection (Golden, k = 4): STAT F1 ADAPTIVE 0.917 / ROBUST 0.905, NONSTAT 0.831 / 0.822. STAT + 기저선 (k = 4): DC +3000 0.00 → 0.89, sine 3000 (주기 8192) 0.00 → 0.74, ramp −4000…+4000 0.08 → 0.91. 고른 후보: DC는 page, 빠른 sine은 128
- 남은 일:
  - HJJ: 위 1–7 대조, PR review, `00` 주장 조건 (Q10), `tmp/realdata` script → `host/realdata/` (`vectors/<name>/`에 I8 3절 형식으로 쓰기, S1)
  - LJH: Vivado (timing 50 MHz, utilization) + bitstream, board `soc_selftest` T8d, `isp.run detect --mode ROBUST` 세 exec bit-exact, E3 ROBUST (board)
  - 같이: S1 결과 (`exp S1`, `fig_S1`)를 proposal slide에
- 결정:

## Q14 (2026-11-14, P6/실험 S1, LJH) [OPEN — HJJ review]

- 배경: HJJ가 실험 실행을 LJH에게 맡겼다 (11/14). `host/realdata/bench10.py`의 10종은 memory 안에서만 만들어지고 `vectors/`에 쓰는 script가 없어 `exp S1`이 돌지 않았다. 아래처럼 정해서 구현했다 (branch `ljh-v9`). HJJ가 보고 다르면 고친다
- 결정 (LJH):
  1. **data는 bench10이 평가하는 trial 그대로:** `host/realdata/write_vectors.py`가 bench10의 loader (`ds_*`, 같은 seed, 같은 순서)를 그대로 불러 trial마다 `vectors/R<nn>_<CODE>_<ii>/`를 쓴다. 10종 259 trial (ECG 43, NSTDB ECG 36, Kepler PDCSAP 15, SAP 15, NSTDB 잡음 24, EEG 84, 지진 6, 음향 20, 진동 10, 중력파 6). 다시 자르거나 scale하지 않는다
  2. **64 page보다 짧은 trial** (Kepler 34–35, 지진 2개 35): `samples.bin`은 0으로 채워 64 page (board load가 64 page를 쓴다), `meta.json` `npages` = 실제 길이, S1은 그 page만 요청한다
  3. **truth와 채점은 bench10과 같게:** `truth.csv` t = bench10 truth peak − `FILTER_DELAY` (Kepler의 x.5는 반올림). `meta.json`에 `match_tol` (주입 8, ECG 54 = 150 ms, Kepler ceil(D/2)+1)과 `ignore_peaks` (Kepler: 다른 행성 transit, TP도 FP도 아님)를 둔다. `evalm.metrics(..., tol, ignore)`가 이것을 쓴다. 기본값은 지금과 같아서 STAT / NONSTAT, E1–E10 결과는 바뀌지 않는다
  4. **필터:** trial의 `h` 그대로 `coef.txt` (Kepler는 transit 길이의 box filter, 나머지는 지금 half-sine). board에서는 load 때 `SETCOEF`
  5. **Golden은 전부, board는 종마다 1개:** `exp S1`은 항상 259 trial 전부를 Golden으로 (`S1_realdata.csv`, `S1_summary.csv`), `--port`면 각 종의 trial 0 (`meta.json` `board: true`, 미리 정한 규칙, 결과를 보고 고르지 않음)을 HW_ISP로 (`S1_board.csv`, bit-exact). 259개 모두 board로 하면 load만 약 3.5 시간이라 bit-exact 확인에는 종마다 1개로 한다. `--sets`로 더 고를 수 있다
  6. **요약:** 종 (`meta.json` `group`)과 mode마다 trial 평균 F1이 가장 높은 k 하나 (bench10 방식). k는 S1 정의대로 2.0 … 5.0 (bench10은 3 … 5). drop > 0인 trial이 있는 k는 고르지 않는다
  7. **실제 data에서의 성능 (S1P, 11/14 추가):** HJJ 의견 "합성 data의 ADAPTIVE와 SW_ISP 비교만으로는 부족하다"에 따라, 종마다 board trial 1개에서 HOST / SW_ISP (P03 core의 software) / HW_ISP를 ADAPTIVE, ROBUST 각각 S1의 best k로 잰다 (3회). SW_ISP는 지금 SoC의 같은 RISC-V core에서 돈다 (P03 그대로의 board는 flash가 없고 8 page만 firmware에 넣을 수 있으며 ROBUST가 빠져 있어 쓰지 않는다. core가 같아 cycle / sample도 거의 같다: E1 148, 지금 SoC 146). `fig_S1`에는 bench10의 ORACLE_G (정답으로 고른 최적 고정 τ)를 표시한다
- 확인: k를 bench10과 같은 3 … 5로 두면 Golden S1 (정수, bit-exact 경로)이 bench10의 float V0 / V9와 10종 모두 0.004 안에서 같다 (예: ECG 0.209 / 0.870 vs 0.209 / 0.871, 중력파 0.608 / 0.898 vs 0.608 / 0.902). 변환이 data를 바꾸지 않았다는 확인
- 질문 (HJJ):
  - 위 1–6이 bench10의 뜻과 같은가? 특히 5 (board는 종마다 trial 0)와 6 (k 범위 2 … 5)
  - Kepler truth의 x.5 반올림은 bench10과 창이 한 sample 다를 수 있다 (0.003 이내 영향). 괜찮은가?
- 결정:

## Q15 (2026-11-19, 주장/MS4, HJJ) [OPEN — 합의됨, SPEC/00·milestones 반영 대기]
- 문서/절: `milestones.md` MS4, `00-claim-and-assumptions.md` 주장, slide S10 "Next bottleneck: the core (75 %) → accelerator"
- 배경: proposal 뒤 연구실 선배 피드백 (`tmp/me/feedback/res-mylab.txt`). "firmware가 이미 byte를 205배 줄이고 65 ms에 끝나는데, HW ISP가 더 빠르다는 것만으로는 accelerator의 이유가 안 된다. firmware가 하면 원래 일 (SSD라면 FTL / host 요청)에 성능 저하나 경합이 생겨서 분리해야 한다는 논리가 필요하다"
- 질문: MS4 "HW ISP가 Host, SW ISP보다 빠르다"를 주장으로 둘 것인가?
- 제안: MS4 주장을 "HW ISP는 detection 동안 core 시간을 줄여 energy를 아끼고 core를 sampling / radio에 비워 둔다"로 바꾼다. 측정은 그대로 두고 (T_e2e, speedup = 결과), 주 지표로 core busy cycle (E10 `compute_fw_cycles`)을 추가한다. 지금 값: ROBUST 64 page firmware 23,117,020 vs HW ISP 194,587 cycle (약 119배). energy는 B12 datasheet 추정과 연결 (core cycle 3.6 mJ). 경합은 저속 sensor (ECG page 5.7 s 중 core 0.13 %)에서는 약하므로 "고속 sensor, bulk query에서"라는 조건을 붙인다
- 결정: (2026-11-19, HJJ + LJH) 제안대로 하되 두 숫자를 구분한다. (1) **core가 하는 일** (E10 `compute_fw_cycles`, HW_ISP는 t_dev − tR − DMA − UART): firmware 361,203 vs HW_ISP 3,040 cycle/page, 약 119배. (2) **core가 깨어 있는 시간**: 지금 firmware는 DMA와 accelerator를 busy polling하므로 (`fw/isp_fw/isp_hw.c` `wait_dma_idle`, `wait_accel_done`) HW_ISP도 page당 8,612 cycle 깨어 있다 (약 42배). tR / DMA 동안 sleep하면 119배에 가까워진다고 조건을 붙인다. energy는 LJH 11/16 갱신값 (NAND 200 MB/s datasheet, 64 page: raw >= 30.7 mJ, firmware 4.4–4.7 mJ, in storage 0.86–1.18 mJ, raw 대비 >= 26배, datasheet 추정). 경합 조건: firmware page당 7.2 ms → ECG 360 Hz 0.13 %, 진동 12 kHz 약 4 %, 음향 44–48 kHz 16–17 %

## Q16 (2026-11-19, 주장/motivation, HJJ) [OPEN — 합의됨, SPEC/00 반영 대기]
- 문서/절: `00-claim-and-assumptions.md`, slide S02–S03, S10
- 배경: 같은 피드백. "signal detection을 모르면 따라가기 어렵고, radio가 병목이라는 것은 알겠는데 실제로 무엇이 문제인지 (왜 적게 / 빨리 보내야 하는지)가 없다. S10 breakdown이 앞에 있어야 한다"
- 질문: motivation 장면 (sensor 종류, sample rate, flash 크기, query 방식)과 손해 지표가 SPEC에 없다. 무엇으로 정하나?
- 제안: 장면 하나로 정한다 = 착용형 ECG patch (raw를 flash에 하루 기록, 나중에 page 범위 + k로 query, BLE로 event만). 손해 지표는 energy (battery 수명)로 하고 B12 숫자를 "datasheet 추정" 조건과 함께 쓴다. 문제 증거는 S10 (a) 측정 (raw 전송 2.86 s 중 99.8 % radio)을 motivation 위치로 옮긴다. core 경합 예시는 고속 data (진동, 음향)로 따로 든다
- 결정: (2026-11-19, HJJ + LJH) 제안대로. 장면 = 착용형 ECG patch 하루치 log (약 15,000 page, 62 MB). 손해는 "battery 수명 %" 대신 **query 한 번의 energy**와 **radio가 켜져 있는 시간**으로 말한다: raw 전송은 radio만 >= 7 J, BLE 700 kbit/s로 약 12분 (92 kbit/s면 약 90분), in storage 약 0.2–0.3 J, core 시간 firmware 약 110 s vs HW_ISP 약 2.6 s (64 page 값을 page 수로 늘린 추정). final deck에서 S10 (a) breakdown을 motivation 위치로 옮긴다

## Q17 (2026-11-24, 논문, HJJ) [OPEN — LJH 상의]
- 문서/절: `paper/esl_paper_overleaf/paper.tex` 전체 (구성, 그림, 표, 지표)
- 배경: 11/24 이영주 교수님 면담 (HJJ, LJH 함께 들음) 피드백 "IEEE 스타일이 아니다". 아래는 HJJ가 정리한 것. 지금 초안은 문단 안에 숫자를 많이 넣은 서술형이고, 기여 번호 목록, 기존 연구 비교표, HW 지표 표가 약하다 (HJJ 추정, 확인 필요)
- 질문: 원고를 어떤 기준으로 IEEE ESL 형식에 맞출 것인가?
- 제안: 감이 아니라 근거로 정한다. (1) 최근 ESL letter 8–10편 (2023–2026, 저전력 sensor node / accelerator / near-memory / event detection)을 같은 표로 분석한다: 절 구성과 쪽수 배분, 기여 쓰는 방식, 그림 종류 (system, block, timing, 결과), 표 종류 (특히 기존 연구 비교표의 열), 지표와 단위, 평가 구성, 한계 위치 (2) 공통 pattern으로 새 outline을 만들어 합의한 뒤 (3) Q18, Q19 실험 결과가 나오면 다시 쓴다. 분석 결과는 `tmp/me/paper/esl-style-analysis.md`. 분석은 HJJ + LJH 나눠서 (11/27까지), 원고는 LJH, 그림 / 표는 HJJ
- 결정:

## Q18 (2026-11-24, 실험 S1/P6/논문, HJJ) [OPEN — LJH 상의]
- 문서/절: `00-claim-and-assumptions.md` 증거, 실험 S1 (`host/realdata/bench10.py`, `write_vectors.py`), 논문 Setup / Accuracy, Table II
- 배경: 11/24 면담 (HJJ, LJH 함께 들음) 피드백 "각 signal에 대해 SOTA와 비교하지 않아도 되는가?". 지금은 모든 detector가 같은 filter 출력을 쓰는 threshold 비교 (고정 τ, running, PACT)만 있고, signal 전용 검출기와의 비교가 없다. 10종 중 Kepler 2종, 중력파는 sensor node 신호가 아니다
- 질문: (1) 평가 data를 어디까지로 할 것인가 (2) signal마다 무엇을 SOTA baseline으로, 어떤 지표로 비교할 것인가
- 제안:
  1. data를 sensor node 신호 7종으로 줄인다: ECG (MIT-BIH), ECG + 전극 잡음 (NSTDB), 전극 잡음 주입, scalp EEG, 지진, 환경 음향, 베어링 진동. Kepler PDCSAP / SAP, 중력파는 뺀다 (7종 결과는 이미 있음: PACT 0.76 vs 정답 고정 τ 0.81)
  2. signal마다 sensor node에서 쓰는 기존 검출기를 문헌의 식과 문헌의 시간 상수 그대로 구현해 같은 data, 같은 채점으로 잰다: ECG = Pan-Tompkins 계열 (Se, +P, F1), EEG = line-length / 진폭 threshold, 지진 = STA/LTA, 음향 = 짧은 시간 energy, 진동 = RMS / kurtosis threshold. byte 쪽은 압축 (lossless, compressed sensing)과 비교
  3. **주 비교 축은 정확도가 아니라 전력 / energy와 범용성이다** (11/24 HJJ 추가). 정확도만으로 비교하면 signal 전용 검출기가 이기는 칸이 생긴다 (예: ECG QRS). 그래서 비교표의 앞 열을 sensor node가 실제로 신경 쓰는 비용으로 둔다: query당 energy (mJ), sample당 energy, HW 비용 (LUT, FF, DSP, BRAM), 보내는 byte. 정확도 (F1)는 그 뒤에 두고, 이기지 못하는 칸도 숨기지 않는다
     - **공정한 비교 조건:** 같은 platform에서 잰다. 전용 검출기를 같은 RISC-V core의 firmware로 돌려 core cycle → energy (지금 energy model과 같은 datasheet 값)로 바꾸고, 필요하면 같은 FPGA에 HW로도 올린다. 문헌의 전용 ASIC 전력 (맞춤 silicon, nW–µW 수준으로 보고됨)은 공정이 달라 직접 비교하지 않고 참고로만 적는다. 이 조건을 빼면 전력에서도 질 수 있다
     - 열: query energy, sample당 energy, HW 비용, byte, F1, 필요한 상태 / 시간 상수, 저장된 log를 다시 물을 수 있나, 보낼 양을 예측하나, 다른 signal에 쓰려면 무엇을 바꾸나
  4. **왜 범용 알고리즘인가, 특화 알고리즘으로는 왜 안 되나** (논문 Introduction / Related Work에 넣을 논증, 11/24 HJJ 추가):
     - (a) **node 하나에 sensor가 여럿이다.** ECG patch에도 가속도 sensor가 있고, 산업용 node는 진동, 온도, 음향을 같이 잰다. 특화 검출기는 signal마다 따로 만들어야 해서 HW / firmware가 signal 수만큼 늘어난다. PACT는 같은 HW에서 filter 계수 16개 (SETCOEF)와 k만 바꿔 모든 signal을 처리한다
     - (b) **질문이 나중에 정해진다.** 기록하고 나서 의사가 다른 기준으로, 엔지니어가 새 결함 모양으로 다시 묻는다. 특화 검출기는 질문 (무엇을 event로 볼지)을 설계할 때 silicon이나 firmware에 고정한다. 읽을 때 쓰는 범용 threshold만 같은 log에 다른 질문을 할 수 있다 (k = 2–5 일곱 번에 raw의 중앙값 4.1 %)
     - (c) **storage 쪽에 넣으려면 작고 고정된 HW여야 한다.** flash 읽기 경로에 들어가는 HW는 signal마다 바꿀 수 없다. PACT는 accelerator 2,432 LUT, BRAM 0으로 작고, 바뀌는 부분은 계수와 k뿐이다. 특화 검출기 (미분, 제곱, 이동 적분, 적응형 이중 threshold, 또는 neural network)를 signal마다 넣으면 면적과 검증 부담이 커진다
     - (d) **둘은 경쟁이 아니라 단계가 다르다.** PACT가 저장 장치에서 event page를 골라 radio byte를 줄이고, 정확한 판정이 필요하면 전용 검출기를 host (또는 그 page에만)에서 돌린다 (5번 2단 구조). 그래서 "PACT가 정확도에서 지는 signal"은 약점이 아니라 역할 분담으로 설명한다
     - 한계도 같이 적는다: signal이 하나뿐이고 질문이 영원히 고정된 장비라면 특화 검출기가 맞다
  5. 후보: PACT가 고른 page에만 전용 검출기를 host에서 돌리는 2단 구조. 결과를 보고 넣을지 정한다
  6. 분담: baseline 검출기 구현은 LJH (firmware 검출기 경험), 채점, energy 환산, 표는 HJJ. 12/3까지
- 결정:

## Q19 (2026-11-24, 실험/P2/P6/논문, HJJ) [OPEN — LJH 상의]
- 문서/절: `00-claim-and-assumptions.md` (page 안 잡음 steady 가정), `01-conventions.md` `PAGE_SAMPLES`, 논문 PACT 절, Energy 절, Table II
- 배경: 11/24 면담 (HJJ, LJH 함께 들음) 피드백 "메모리에 align한 것과 안 한 것의 비교 (정량적 이득 분석). 1K, 2K, 4K, 8K 등 어디서 이득이 있는지 system 관점에서". 지금 논문은 창 = page (4 KB = 2,048 sample)의 이득을 주장만 하고 창 크기, align 여부를 독립 변수로 잰 적이 없다. running 128 / 2,048 (Table II)은 align 안 한 sliding 창의 한 예일 뿐이다
- 질문: (1) 창 크기와 align 여부를 어떻게 정의하고 무엇으로 비교할 것인가 (2) 공통 상수 `PAGE_SAMPLES`와 RTL은 어떻게 할 것인가 (3) 실제 NAND가 여러 page를 동시에 읽을 수 있다면 창 > page인 경우를 어떻게 셀 것인가
- 제안:
  1. 용어: 창 = threshold를 정하려고 잡음과 기저선을 추정하는 구간. align = 창 경계가 flash page 경계와 같음
  2. 축 A (align 상태에서 창 크기 = page 크기): W = 1, 2, 4, 8, 16 KB (512 … 8,192 sample). 기저선 block은 128 sample 고정, page당 block 수 = W / 128. 지표: F1 (Q18의 7종), 잡음 2배 직후 page의 false event, 보내는 byte, query energy, 한 page만 물었을 때 같은 답 비율
  3. 축 B (같은 W에서 align vs 안 함): align (PACT, 창마다 tR 1번, RAM buffer 없음, 상태 없음) / 어긋난 고정 창 (offset W/2, 창마다 tR 2번 또는 W 크기 RAM buffer) / sliding running (상태와 시간 상수 필요). 같은 지표
  4. 가설: 같은 W면 정확도는 비슷하고, align의 이득은 system 쪽 (tR 횟수, RAM buffer, 상태 없음 → energy와 면적)에 있다. 이것을 숫자로 보이는 것이 목표
  5. 방법: algorithm은 Python (bench10 V9 float를 page 크기 인자로. golden과 0.004 이내 일치 확인됨), energy는 지금 논문의 datasheet model을 tR 횟수, page register 읽기, SRAM buffer, core cycle로 넓힌다. **`PAGE_SAMPLES`, `defs.py`, RTL은 바꾸지 않는다.** FPGA 재측정은 결과가 의미 있을 때만 따로 정한다
  6. NAND 동작 확인 (datasheet, HJJ): tR 한 번 = plane 하나의 page 하나, multi-plane read (plane 2–4개 칩), cache read (다음 tR 겹치기), SPI NAND의 page 크기 (2 / 4 KB)와 plane 수, page register 반복 출력 (read from cache 반복) 가능 여부. 창 > page는 tR 2번 또는 multi-plane read로, 창 < page는 page register 일부 출력으로 센다
  7. 분담: HJJ (P6). 11/30까지
- 결정:

## Q20 (2026-11-24, SPEC 연구 층, HJJ) [방향 동의 — LJH 11/24 카톡, 세부는 Q22]
- 문서/절: `README.md`, `00-claim-and-assumptions.md`, `experiments.md`, `milestones.md` (v2), `archive/v1-1110/` (v1), `CHANGELOG.md`
- 배경: Q17–Q19와 논문 방향 (범용 1단 검출을 read path로, `tmp/me/paper/paper-direction.md` v1, `paper.tex` v2 placeholder)에 맞춰 무엇을 주장하고 어떤 실험으로 보일지 SPEC에 고정할 필요가 있다. v1 연구 층은 F1, data 10종, speedup 중심이라 새 논문과 맞지 않는다
- 질문: 연구 층을 v2로 바꾸고 v1을 archive하는 것에 동의하는가? 특히 (1) 주 지표 recall vs bytes와 운영점 규칙 bytes@R95 (2) 검출기 D1–D6의 parameter (3) X5의 2단 pipeline 정의 (A1 event만 / A2 event + raw 창) (4) 분담 (X4, X7은 LJH, 나머지 HJJ)과 날짜
- 제안: 구현 층은 그대로 두고 연구 층만 v2로 바꾼다 (hjj branch에 제안으로 올림). 결과를 보기 전에 규칙을 고정하는 것이 목적이므로 합의 뒤 바꾸려면 `CHANGELOG.md`에 남긴다. 외부 관점 검토 (실험 설계 review)를 한 번 받은 뒤 반영한다
- 결정:

## Q21 (2026-11-24, 주장/실험/논문, HJJ) [동의 — LJH 11/24 카톡 (1단만 low power, 2단 SOTA는 host)]
- 문서/절: `00` 0.0절과 A7, `experiments.md` 1.3절 (bytes), X5, `paper.tex` (Intro 2문단, Architecture, One Knob, Metrics)
- 배경: 범용 1단 + 특화 2단 구조에서 2단은 1단이 radio로 보낸 것만 보고 판정한다 (radio 대역폭을 아끼려면 이 방식뿐). 그런데 v2 SPEC의 주 지표 bytes는 event 목록 (8 · M)만 세고, X5 A2는 raw 창 (256 B / event)을 받는다고 해서 서로 맞지 않았다. event 목록 (시각, 크기)만으로는 2단이 파형을 볼 수 없어 판정할 거리가 없다 (실제 예: 신경 implant는 spike 파형 조각을 보내 host에서 sorting, 지진망은 trigger 앞뒤 파형을 보내 위상 판독)
- 질문: (1) node가 event마다 주변 raw 창 W2를 기본으로 보내고, 주 지표 bytes에 창을 포함하는 것에 동의하는가? (2) 2단은 host (폰, gateway, 서버)에서 돌아 node energy 예산 밖이고, low power가 필요한 것은 1단뿐이라는 논리를 논문과 SPEC에 명시하는 것에 동의하는가?
- 제안:
  1. bytes = 8 · M + 2 · (W2 = 128 sample 창의 합집합 sample 수). 창이 겹치면 합친 구간만. event 목록만 (8 · M)은 보조 열. 검출기마다 같은 규칙이라 같은 recall에서 후보를 적게 고르는 쪽이 이기는 비교 구도는 그대로다
  2. 결과: event가 촘촘한 신호 (ECG, page당 약 7.3박동 → raw의 약 46 %)는 radio 이득이 작다. 이득은 드문 event (지진, 진동 고장, spike)에서 크다. ECG는 "byte vs 정확도 선택지"로 정직하게 보인다. raw가 flash에 남아 다른 k나 구간으로 다시 물을 수 있다는 점은 모든 신호에서 남는다
  3. SOTA 비교 (Q18): 특화 SOTA 검출기는 경쟁 상대가 아니라 우리 뒤에 붙는 2단이 될 수 있다. 전력 비교는 1단끼리 (같은 platform), 최종 정확도는 "PACT + host SOTA" (X5)로 보인다. node energy = 1단 계산 + flash 읽기 + radio 송신, host 계산은 빠진다
  4. 2단 지연 시간: 조기 경보처럼 즉시 판정이 필요한 경우 radio 왕복이 문제지만, 우리 대상 (저장 뒤 나중에 묻는 log)은 해당하지 않는다 (범위에 적음)
  5. 반영 (hjj, 제안): `00` A7 / 0.0절, `experiments.md` 1.3절과 X5 주의, `CHANGELOG.md`, `paper.tex` 4곳. W2 값을 신호마다 정하는 것은 X1에서 고정
- 결정:

## Q22 (2026-11-26, SPEC v2.1 실험 규칙, HJJ) [OPEN — LJH 확인]
- 문서/절: `00` (0.0, C2–C6, A6, 0.5), `experiments.md` v2.1 전체, `CHANGELOG.md` v2.1
- 배경: 11/24 방향 (범용 1단 + host 2단, Q20 / Q21)에 LJH가 동의했다. 실험을 돌리기 전에 외부 관점 review 2건 (`tmp/me/paper/review-*.md`)의 지적을 규칙에 반영해야 결과를 보고 고른 것처럼 보이지 않는다. 기존 결과로 보면 v2 규칙 (7종 평균 recall ≥ 0.95, 공통 k)은 PACT 자신도 grid 안에서 못 맞춘다 (k = 2.0에서 0.936)
- 질문: 아래 결정을 v2.1 규칙으로 확정해도 되는가?
- 제안 (HJJ가 정해 반영함, 다르면 말해 주세요):
  1. **기여를 좁힘:** raw를 저장하므로 어떤 검출기든 읽을 때 돌릴 수 있다. 새로운 것은 page 하나로 끝나 warm-up이 필요 없는 adaptive 1단과 그 HW. Table I의 When / Re-q. 열은 warm-up page 수와 일관성 열로 바꾼다
  2. **운영점:** 종별 knob (주 표) + 공통 knob (leave-one-signal-out) 두 표, 종별 recall 제약, R 미달 표시, byte 예산 운영점 (ρ ≤ 2)
  3. **split:** group 단위 LOGO (record, 환자, station, file). MIT-BIH에서 118, 119 제외
  4. **baseline 공정성:** 모두 읽을 때 같은 조건, 구조 grid tuning 허용, 공통 비교식과 위치 정의, ablation 2개 (page MAD, sliding PACT)로 추정기와 align 기여를 분리
  5. **설계에 안 쓴 실제 event data 1종 필수 (X1b):** 지진 P파 pick (1순위) 또는 CWRU 고장 베어링. 11/30까지 못 하면 한계로 적음
  6. **energy:** 외부 bus에서는 1 pass + buffer가 더 쌀 수 있다. 그러면 buffer 없음은 면적 이득으로만 말한다. 칩 값은 X0a datasheet로 바꾼다
  7. **X5:** "한 번 묻는 byte / 정확도에서 이긴다"를 빼고 "여러 번 물을 때 누적 energy"로. PT 재현부터
  8. **X4 (LJH):** PACT firmware 행 (E10 361,203 cycle/page)을 같은 표에
  9. 분담은 v2와 같다 (X4, X7 LJH, 나머지 HJJ)
- 결정:

## Q23 (2026-11-26, P3/P4 HW·실험, HJJ) [OPEN — LJH 상의]
- 문서/절: `02-algorithm.md` (filter reset at request start), `I*` (요청 시작), X6
- 배경: X6에서 one-page query가 filter를 0에서 시작하면 DC offset이 있는 신호 (ECG)에서 page 첫 15 sample에 거짓 event가 생긴다. whole-log query와 page 일관성이 NSTDB-ECG 1.6 %, ECG 77 %로 떨어진다 (모든 검출기 공통 front-end 문제). 앞 page의 마지막 15 sample (30 B)만 읽으면 해결된다
- 질문: (1) HW / firmware의 요청 시작을 "start_page 앞 15 sample로 filter를 채운 뒤 시작"으로 바꿀지 (interface와 golden이 바뀜) (2) 아니면 논문에 한계로 적고 host가 zero-sum 계수를 쓸 때만 문제라고 할지
- 제안: 이번 학기는 (2)로 논문 한계에 적고, (1)은 다음 단계. 바꾸면 `02`, golden, RTL, firmware를 함께 고쳐야 하므로 혼자 바꾸지 않는다
- 결정:

## Q24 (2026-11-27, 주장/실험/논문, HJJ) [OPEN — LJH 상의]
- 문서/절: `00` (주장), `experiments.md` X8, `tmp/me/paper/1127-gap-analysis.md`, `1127-g1-prior-work.md`
- 배경: X2–X1b 결과로 PACT는 같은 byte의 정확도에서 범용 1단을 이기지 못했고, 1단의 기준 (template, k)은 신호 종류 사이에서 옮겨 가지 않았다 (모든 검출기). 같은 종류 안에서는 옮겨 간다. 선행연구 중 DIVA (video)가 "저장된 과거 data에 cloud가 맞춘 판별기 적용"을 했고, 1-D 저전력 sensor node에서는 비어 있다
- 질문: 논문의 중심을 "닫힌 고리: host의 SOTA 2단이 짧은 probe로 1단 (template 16개, k)을 맞추고 flash에 저장된 과거 log를 다시 묻는다"로 옮겨도 되는가? HW는 바꾸지 않는다 (SETCOEF / K 경로 그대로)
- 제안: X8로 시험 (판정 기준 미리 고정). 통과하면 논문과 final을 이 framing으로, 실패하면 지금 확인된 결과로 정직하게 줄인 판으로. PACT-1P (구조 변경)는 보류
- 결정:


## Q25. page 단위 event (v3)를 main 규칙으로 할까? (2026-11-29, HJJ, P1/P3/P5, branch `tmp`)

- **질문:** page 끝에 열린 event를 매 page 닫는 규칙 (`PAGE_SCOPED_EVENTS` = 1)을 main에 넣어도 되나? LJH PhD 마감 (12/6) 중이라 `tmp`에 먼저 구현했다
- **바뀐 것:** `SPEC/CHANGELOG.md` v3 항목. RTL은 그대로, firmware가 page마다 FLUSH. golden / tb / SoC sim 모두 PASS
- **내 안:** 넣는다. 논문의 첫 결과 (exact from any page)가 구현으로 성립한다. board 재확인 (S1 몇 run)만 board가 생기면 한다
- **결정:** (LJH 확인 후)

## Q26. page buffer (1 RAMB36)로 page당 flash를 한 번만 읽을까? (2026-11-29, HJJ, P1/P3/P5, branch `tmp`)

- **질문:** accelerator에 4 KB page buffer와 REPLAY 명령을 넣어 page당 DMA를 1번으로 줄인 v3를 main에 넣어도 되나? ("BRAM 0" 장점은 사라짐)
- **근거:** X15b, gate D1 (리뷰어 2명 A안). CHANGELOG v3 page buffer 항목
- **내 안:** 넣는다. energy 주장 (page 한 번 읽기)과 HW가 일치한다. board 확인은 board가 생기면
- **결정:** (LJH 확인 후)

## Q27. 요청 시작 filter history (HIST CSR + history flag)를 main에 넣을까? (2026-11-30, HJJ, P1/P3/P5, branch `tmp`)

- 배경: 논문의 주장 "page 하나만 읽어도 전체 log와 같은 답"은 page 앞 15 sample (read model의 H)이 있어야 성립한다. 지금까지 RTL은 요청 시작에서 filter history를 0으로 두어, page j 하나만 요청하면 history 없는 답이 나왔다 (X6b: 17.8 % page가 다름). 13,318 / 13,318 일치 (X19)는 기준 model에서 확인한 것이었다
- 바꾼 것 (tmp): `ACCEL_HIST[0..7]` CSR (0xE0–0xFC, RESET 0, BUSY 중 쓰기 무시), DETECT mode byte bit 7 = `DETECT_FLAG_HISTORY` (flag 없으면 동작 그대로), firmware `hw_read_history` / `hw_set_history`, SW 경로 (`sw_carry`로 history 칸), golden `history=True`, 새 test (host 63 PASS), SoC program `hw/sw/page_agree.c` (8 page: HW / SW 한 page + history = 전체 요청 8 / 8, history 없으면 4 / 7 다름). accel tb 56 / 56, DMAC tb 22 / 22, SoC 전체 PASS
- 내 안: main에 넣는다 (기존 요청과 호환, LUT 소폭 증가). 지환님 확인 필요: CSR 주소 배치와 flag 위치

## Q28. accelerator에 RUNNING mode (page-restarted running mean)를 넣을까? (2026-11-30, HJJ, P1/P3/P5, branch `tmp`)

- 배경: 새 리뷰어 2명이 "board에서 검증한 datapath가 PACT를 구현하지만, 논문의 결과는 더 단순한 page-restarted running mean이 같거나 낫다"고 지적. 사용자가 HW에 추가하기로 결정
- 바꾼 것 (tmp): `02` 3.6 (정의), I1 mode 3 (tau 칸 = sb | ss << 8), I2 `RM_CTL` / `RM_K` / `RM_B0` / `RM_S0` (0x24–0x30, RESET 0), RTL 3 stage 추가 (DONE latency 4 → 7, 한도 32 안), firmware `hw_detect_page` RUNNING 경로 (통계는 BSUM / LSUM / LOC table 재사용). SW_ISP는 RUNNING을 받지 않는다 (BAD_PARAM)
- 내 안: main에 넣는다 (다른 mode는 RESET이 RM_CTL = 0으로 만들어 그대로). 지환님 확인 필요: CSR 주소, tau 칸 재사용
- 결정: (LJH 확인 후)

## Q29. RUNNING에 lookback L (RM_CTL.KEEP bit)을 넣을까? (2026-11-30, HJJ, P1/P3/P5, branch `tmp`)

- 배경: X37에서 page마다 앞 L page부터 다시 시작하는 running mean (L = 2)이 stateful과 같은 정확도 (recall 0.95의 byte 11.76 % vs 11.93 %)를 내고, 답은 요청 형태와 무관하다. X36: 무선이 약 40 nJ/bit보다 비싸면 (802.15.4, LoRa) L = 2가 에너지도 가장 작다. re-framing (bounded lookback)의 HW 근거
- 바꾼 것 (tmp): `02` 3.6.1 (정의), I1 RUNNING tau 칸 bits[15:12] = L (0이면 지금과 같음), I2 `RM_CTL` bit1 `KEEP` (ARM이 Bm, Sd를 RM_B0 / RM_S0에서 다시 싣지 않음), defs `ACCEL_RM_KEEP`, `RM_TAU_L_LSB`, `RM_L_MAX`. RTL은 ARM의 load 조건 두 줄, firmware는 page마다 RESET → page s (통계) → page s + 1 … a (KEEP, DETECT만)
- 내 안: main에 넣는다 (L = 0과 KEEP = 0이면 동작 그대로). 지환님 확인 필요: tau 칸 bits[15:12] 재사용, RM_CTL bit1
- 결정: (LJH 확인 후)

## Q30. staggered lookback (RM state 3 slot, RM_CTL LOAD / OUT / MULTI)을 넣을까? (2026-11-30, HJJ, P1/P3/P5, branch `tmp`)

- 배경: 리뷰 L-emb W6 "keep bit은 mux 하나이고, range query에서 R = q + L이 되려면 (L + 1) page buffer가 필요한데 만들지 않았다". state를 3 slot으로 두면 page buffer 하나로 연속 요청을 q + L read, page마다 pass 3회로 처리한다 (`02` 3.6.2)
- 바꾼 것 (tmp): `02` 3.6.2, I2 `RM_CTL` bits[13:12] LOAD, [15:14] OUT, bit16 MULTI; state load는 DETECT ARM에서만, 갱신은 DETECT pass에서만 (기존 mode는 결과가 같음); defs `RM_SLOTS`, `ACCEL_RM_LOAD_LSB`, `ACCEL_RM_OUT_LSB`, `ACCEL_RM_MULTI`
- 내 안: main에 넣는다 (MULTI = 0이면 그대로). 지환님 확인 필요: RM_CTL 폭 17 bit, slot 수 3
- 결정: (LJH 확인 후)

## Q31. 거꾸로 시작 (backward-pass start, RM_CTL REV, tau bit 16)을 넣을까? (2026-11-30, HJJ, P1/P3/P5, branch `tmp`)

- 배경: 리뷰 N-emb / O-emb "에너지 model이 BLE에서 가장 싸다고 한 설계 (읽기 없는 거꾸로 시작, 1.04배)를 만들지 않았다". page buffer를 거꾸로 replay하는 pass 하나로 page-local 비용 대부분을 읽기 없이 지운다 (`02` 3.6.3)
- 바꾼 것 (tmp): `02` 3.6.3, I1 tau 칸 bit 16, I2 `RM_CTL` bit17 REV (거꾸로 읽기, word 안 sample 순서 교환, filter history 0, event 없음, pass 끝 commit 없음); defs `RM_TAU_REV`, `ACCEL_RM_REV`
- 내 안: main에 넣는다 (REV = 0이면 그대로). 지환님 확인 필요: RM_CTL 폭 18 bit, 거꾸로 pass에서 filter history를 0으로 두는 정의 (page 끝 15 sample 근처만 앞으로 filter한 것과 다름)
- 결정: (LJH 확인 후)
