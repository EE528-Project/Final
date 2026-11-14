# P5. Firmware (RISC-V C)

**Owner:** LJH  **Block:** B4  **Interfaces:** I1 (device 쪽), I2, I3, I6

## 목표

I1 protocol을 처리하고 세 mode (HOST, SW_ISP, HW_ISP)를 실행한다. SW_ISP는 `02-algorithm.md`를 bit-exact로 구현한다. 그리고 proposal용 SW baseline (MS1)을 **먼저** 만든다.

## 소유 파일

```
 fw/baseline_sw/      MS1 quick baseline on unmodified P03 (T5.0)
 fw/isp_fw/           main firmware
   main.c             command loop, DETECT dispatch
   proto.c/.h         I1 framing
   isp_sw.c/.h        SW_ISP detection, tau_from_sum
   isp_hw.c/.h        HW_ISP driver (I2, I3)
   isp_v9.c/.h        ROBUST location candidates and selection (02-algorithm 3.5),
                      shared by SW_ISP and HW_ISP
   Makefile, start.s, isp_fw.ld   (from P03 uart_sorter_dma)
```

## 공통 함수 (이름 고정)

```
 uint32_t tau_from_sum(uint32_t sum, uint16_t K);          // 02-algorithm 3.3
 void     sw_detect_page(const int16_t *x, uint32_t j, ...);  // SW_ISP, signature free
 int      hw_detect_page(uint32_t flash_page, uint32_t j, ...);
```

- `tau_from_sum`은 SW_ISP와 HW_ISP가 **같은 함수**를 호출한다
- 상수와 주소는 `isp_defs.h`에서만 가져온다

## Memory 제약

- main memory 64 KB (code + data + stack). page buffer: x 1 page (4 KB) + y 1 page (8 KB) 정도로 제한
- 큰 data는 flash에만 있다

## Task

| ID | 내용 | MS | 의존 |
|---|---|---|---|
| T5.0 | **MS1 baseline (P03 그대로의 board):** C header에 넣은 STAT 앞부분 8 page (32 KB)로 SW detection (ADAPTIVE k = 4) → cycle 수 보고. raw 32 KB를 UART로 보내는 모드. 출력 형식은 T6.0과 맞춘다 (간단한 ASCII 가능) | MS1 (11/12) | T1.3 |
| T5.1 | I1 framing + PING / WRITE / READ / SETCOEF. flash 대상 WRITE / READ의 board 확인은 T4.7 이후 | MS3 | T4.1, T1.1 (board: T4.7, T6.2) |
| T5.2 | `tau_from_sum` + SW_ISP detection (page limit, flush), bit-exact | MS3 | T5.1 (board: T4.7, T6.3) |
| T5.3 | HOST mode: page를 AHB로 읽어 RAW로 보내기 | MS3 | T5.1 (board: T4.7, T6.3) |
| T5.4 | HW_ISP driver (I2 4절, I3 2절 순서, `FLASH_CTRL`, timeout 1,000,000 cycle) | MS3 | T5.1, I2, I3 |
| T5.5 | DETECT dispatcher, END (n_events, t_dev, t_tx, drop, flags) | MS3 | T5.2–T5.4 |
| T5.6 | ROBUST (V9): `isp_v9.c` (후보, 선택), SW_ISP ROBUST, HW_ISP ROBUST driver (I2 4절), DETECT mode 2 | MS3 | T5.2, T5.4, T1.8 (HW: T3.6) |

- SW_ISP 알고리즘은 board 없이 먼저 검증할 수 있다: `isp_sw.c`를 PC에서 `gcc`로 빌드해 `samples.bin`으로 돌리고 expected와 비교하는 작은 test (`fw/isp_fw/test_host/`)를 둔다

## Done when

- T5.0: board에서 cycle 수와 event 목록이 나오고, event 목록이 Golden (같은 8 page, start_page = 0, npages = 8)과 같다
- T5.2: SW_ISP DETECT (STAT, NONSTAT, 표준 설정)의 EVENTS / END가 expected와 완전히 같다 (board, P6 script로 확인)
- T5.3: HOST mode RAW를 이어 붙이면 `samples.bin`의 해당 범위와 같다
- T5.2 (사전): `test_host`에서 PC 빌드한 `isp_sw.c`가 expected와 같다
- T5.6: `test_host`의 ROBUST run (표준 설정 + K = 1 drop)이 expected와 같다 (page별 cand 포함). SoC에서 SW_ISP, HW_ISP ROBUST가 expected와 같다 (`tb_soc_isp`, `soc_selftest` T8d)
- T5.4: build가 되고, register 접근 순서가 I2 4절 / I3 2절과 같다 (code review checklist). end-to-end 통과는 P4 `tb_soc_isp`와 board에서 확인
- 모든 ERR code가 해당 조건에서 나온다 (P6 test)
