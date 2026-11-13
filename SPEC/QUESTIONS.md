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

## Q10 (2026-11-13, P1/실험 S1, HJJ) [OPEN — LJH 확인 필요]
- 문서/절: `00-claim-and-assumptions.md` (주장, A2, A4), `experiments.md` Stretch S1, `02-algorithm` 9절 (계수)
- 배경: "합성 data에서만 되는 것 아니냐"에 답하려고 실제 data로 확인했다. 자료와 script: `tmp/realdata/README.md` (repo 밖, 1–4차)
- 진단 (실제 ECG 12 record + 가정을 하나씩 깨는 합성 실험): 실패 원인은 독립인 4가지, 책임 부품이 각각 다르다
  1. nuisance (기저선) → filter. 지금 계수 (DC gain 1)는 흔들림이 σ만큼만 있어도 무너진다. 계수 합 0은 이를 막지만 pulse 성분도 지워 SNR이 절반 아래로 (ρ = 0.43)
  2. 목표가 σ 추정을 오염 (A2) → 추정기. event가 촘촘하고 크면 τ/σ가 k를 벗어난다. 오염 g는 밀도와 A/σ로 계산 가능
  3. 잡음 꼬리 모양 (A4) → k에서 P_exc로 가는 Q 함수. 두꺼운 꼬리면 FP 증가
  4. 간섭 (목표가 아닌 구조 신호, 예: ECG T파) → CFAR 범위 밖
  - ECG는 1, 2, 4가 동시에 깨진 경우라 "좋은 ECG 검출기" 비교 (Pan-Tompkins F1 ≈ 0.99)는 우리 기여를 보여주는 질문이 아니다. 심박은 드물지도 않다 (page당 약 7개)
- 1층 pilot (실제 잡음 NSTDB bw / em / ma + 위치를 아는 pulse 주입, golden model, 지금 filter, k = 4):
  - **같은 page 2-pass threshold가 실제 잡음에서 성립한다.** τ/σ_잡음 (p10–p90): ADAPTIVE 약 3.9–6.2, FIXED 2.8–16.9. 잡음 크기가 변하는 bw / ma / MIX에서 F1 0.34 → 0.71, 0.29 → 0.66, 0.40 → 0.69 (MIX FP 27 → 7). 크기가 거의 일정한 em은 0.74 → 0.75 (대조군)
  - **예측은 실제 잡음에서 FP를 1.75–3.5배 적게 본다** (꼬리가 두꺼울수록, kurtosis 0.4 → 5). 합성 data의 10% 일치보다 넓다
  - **filter는 지금 계수가 실제 잡음에서도 낫다.** 계수 합 0은 em / ma에서 FP 185–328 (고주파 burst 통과). SNR 최대로 filter를 고르는 규칙은 false alarm 쪽을 안 봐서 틀린다 → page마다 filter 바꾸기는 하지 않는다
- smoke test (실제 하드웨어 경로): 음수 계수, 기저선 흔들림, 실제 ECG vector로 P3 RTL 35 run, firmware SW_ISP 204 run, SoC (실제 core + `isp_fw`) 6 set (ECG203 `+FULL` 4,512 check 포함) 전부 golden과 bit-exact. 다른 data와 계수에 하드웨어 / firmware 변경이 필요 없다
- 질문: 이 결과로 설계, 계획, 주장 중 무엇을 바꿔야 하나
- 제안:
  - **바꾸지 않는다:** 하드웨어, firmware, 표준 계수 (`02` 9절), golden vector, 보정값, MS1–MS6
  - **주장에 유효 조건 (`00`):** "k sets the rate of noise-induced false alarms; predictable when (C1) the filter removes nuisance, (C2) contamination g is small, (C3) the noise tail is known." 간섭 (원인 4)은 범위 밖. C1–C3은 data에서 잴 수 있다
  - **S1을 실제 data 2층 평가로 바꾼다 (board 불필요, 담당 HJJ):**
    - 1층 (먼저): 실제 잡음 + 주입 pulse (NSTDB). 기여 1 (같은 page adaptive threshold, FIXED 대비), 기여 3 (예측과 그 범위)을 정답이 정확한 실제 잡음에서 잰다. MS2의 합성 NONSTAT을 보완. 예측은 꼬리 보정 (Q 대신 잡음 구간에서 잰 꼬리)을 시험
    - 2층 (proposal 뒤): 실제 event (MIT-BIH). 기준은 host가 raw를 받아 Pan-Tompkins로 처리. 장치는 낮은 k로 recall, host는 후보만 검증해 precision (간섭 처리)하는 역할 분담으로 정확도 대 전송량을 비교. 처음엔 host에서 byte 계산으로, 효과가 보이면 I1 event에 폭 정보를 실을지 따로 정한다
    - script (`run_ecg.py`, `stress.py`, `smoke_vectors.py`, `l1_injection.py`)를 repo (`host/realdata/` 제안)에 올릴지 함께 정한다
  - 일정: X1 (11/14)에는 조건이 붙은 주장 + "real-noise injection으로 검증" 한 줄. 1층 정리는 11/15–17, 결과가 서면 proposal (11/18)에 넣는다
- 결정:
