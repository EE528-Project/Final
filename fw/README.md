# fw/ — P5 Firmware (Team 16)

> Owner: LJH (P5; `fw/lib/`은 P4). 기준: `SPEC/parts/P5-firmware.md`, `SPEC/interfaces/I1`, `I2`, `I3`, `I6`, `SPEC/02-algorithm.md`.

## 1. 구성

```
 fw/
   lib/            P03 151_library copy (types.h, uart.c/h, ascii.c/h, memory_map.h, start.s, link.ld)
                   dma_hw.h (P4: flash용으로 갱신), isp_defs.h (P1 생성, 고치지 않음)
   isp_fw/         main firmware (I1, HOST / SW_ISP / HW_ISP)
     main.c        command loop, DETECT dispatch, END
     proto.c/.h    I1 framing, UART, cycle counter
     isp_sw.c/.h   SW_ISP (02-algorithm bit-exact), tau_from_sum
     isp_hw.c/.h   HW_ISP driver (I2, I3)
     start.s, isp_fw.ld, Makefile
     test_host/    isp_sw.c를 PC gcc로 build해서 Golden expected와 비교 (T5.2 사전 검사)
   baseline_sw/    T5.0 MS1 baseline (원래 P03 board용, STAT 8 page를 C header로)
   tools/          bin2hex.py, fix_mul_shadow.py, check_image.py
```

## 2. Build

```
 make -C fw/isp_fw                     # -> fw/isp_fw/build/isp_fw.hex
 make -C fw/baseline_sw                # (vectors/STAT 필요) -> build/baseline_sw.hex
 make -C fw/isp_fw/test_host           # PC: 68 settings vs Golden
 make CROSS=riscv64-unknown-elf- ...   # toolchain prefix (기본 riscv-none-embed-, 수업 xPack GCC 8.3)
```

`python3`가 필요하다 (hex 변환과 아래 두 도구). `.hex`는 P03과 같은 형식 (한 줄에 32-bit word 하나)이라 BIOS loader로 그대로 보낸다.

board 적재: 수업 loader script 또는 `fw/tools/load_hex.py` (BIOS `file` / `j` 명령, word마다 0.5 ms pause, echo 비교로 적재 확인, `--monitor`로 출력 보기). BIOS는 쉬지 않는 입력을 따라가지 못하므로 pause가 필요하다 (`hw/README.md` 8절).

`load_hex.py`는 stop bit 2개로 보낸다 (P03 bitstream의 receiver도 문제없이 받도록, `SPEC/QUESTIONS.md` Q9). firmware가 응답하지 않을 때는 `python fw/tools/probe_uart.py --port COMx`로 PING을 천천히 / 빠르게 보내 raw byte를 본다.

### Build flow와 이유 (`SPEC/QUESTIONS.md` Q7)

```
  .c --gcc -S--> .s --fix_mul_shadow.py--> .fix.s --as--> .o --ld --no-relax--> .elf
                                                                                  |
                                          check_image.py (fail = no image) <------+
                                                                                  |
                                          objcopy -> .bin -> bin2hex.py -> .hex <-+
```

P03 core (원래 P03 SoC 포함)에는 **taken branch / `jal` / `jalr` 바로 다음 word ("shadow")가 곱셈으로 decode되면 jump가 사라지는** bug가 있다. core는 shadow word를 opcode와 상관없이 `bits[31:25] = 0000001`, `bits[14:12] = 000 / 001`이면 multiply로 보고 multi-cycle stall을 시작하며, 이때 jump를 잃는다. 해당 word: `mul`, `mulh`, `addi rd,rs,32..63`, offset +32..+62의 `beq`/`bne`, offset 32..63의 `lb`/`lh`/`sb`/`sh`/`jalr`, 일부 `lui`/`auipc`. jump 뒤가 아니면 정상이다. 실제로 처음 build한 firmware는 DETECT parameter 검사 branch와 `send_events`의 함수 호출이 사라졌다.

- `fix_mul_shadow.py`: 모든 branch / jump / call / ret 뒤에 `nop`을 넣는다 (offset은 link 때 정해지므로 전부). not-taken branch에 1 cycle
- `check_image.py`: 최종 ELF에서 jump + 위 조건 word 쌍, 그리고 core에 없는 `div`/`rem`과 FPU 명령이 하나라도 있으면 실패
- 그래서 C에서 나눗셈 (`/`, `%`)을 쓰지 않는다 (shift로). 곱셈은 core가 지원한다

이 flow 없이 build한 image는 `check_image.py`가 잡는다 (예: 원래 build에서 8곳).

## 3. isp_fw

| 요청 | 처리 |
|---|---|
| PING | ACK `0x00010000` |
| WRITE | frame 전체를 받은 **다음에** flash에 쓴다 (첫 `sw`가 tR 동안 core를 멈추므로, 받는 중에 쓰면 높은 baud에서 byte를 잃는다). 오류 순서: LEN → BAD_LEN, offset / 정렬 / 범위 → BAD_RANGE |
| READ | flash word load → DATA |
| SETCOEF | Σ\|h\| ≤ 32767 검사, 저장, Accel `COEF[i]`에 씀 |
| DETECT | 검사 순서 (Q5): exec → range → (ISP만) mode / K / tau / coef. 그다음 `COUNTER_RST`, `FLASH_CTRL = CLOSE_PAGES` (모든 exec), 실행, END |
| 그 밖 | BAD_OP. LEN > 4100이면 header만 읽고 BAD_LEN 후 SYNC를 다시 찾는다 (`fake_device.py`와 같음) |

### DETECT 실행

| exec | page마다 | 비고 |
|---|---|---|
| HOST | flash page를 AHB로 읽어 buffer에 (첫 load에서 tR) → RAW(j) | 읽기는 frame 함수 밖이라 t_tx에 안 들어감 |
| SW_ISP | page 읽기 → `sw_detect_page` (y 한 번 계산해 SUM과 detect에 재사용) → EVENTS(j) (n ≥ 1) | 마지막 page는 flush 포함해 한 번 |
| HW_ISP | `hw_detect_page`: [ADAPTIVE] ARM_STATS + DMA + DONE + `tau_from_sum(SUM, K)` → TAU → ARM_DETECT + DMA + DONE → pop all → [마지막] FLUSH + pop → EVENTS(j) | timeout 1,000,000 cycle → ERR HW_TIMEOUT (END 없음) |
| SW_ISP, ROBUST | y → block 합 16개 → `v9_locations` → S_c 4개 한 번에 (S_0 = SUM) → c* → `tau_from_sum(S_c*, K)` → d = y − L_c*[b]로 event | `SPEC/02-algorithm.md` 3.5 |
| HW_ISP, ROBUST | ARM_STATS + DMA → `BSUM` 16개 → `v9_locations` → `LOC_DATA` 64번 → ARM_STATS + DMA → `LSUM` 5개 → c*, τ → `LOC_SEL`, TAU → ARM_DETECT + DMA → pop | I2 4절. tR은 첫 DMA에만 |

### ROBUST (V9) — `SPEC/02-algorithm.md` 3.5, `SPEC/QUESTIONS.md` Q13

HJJ의 Q10 V9를 Q13의 bit-exact 규칙으로 구현한 것이다 (branch `ljh-v9`, HJJ review 후 `main`).

| 파일 | 내용 |
|---|---|
| `isp_fw/isp_v9.c/.h` | 후보 위치 (`v9_locations`: 512 / 256 / 128 block의 guard 이웃 중앙값, page 중앙값)와 선택 (`v9_select`). SW_ISP와 HW_ISP가 같은 함수를 쓴다 (`tau_from_sum`처럼). 상수는 `isp_defs.h` (`ISP_MODE_ROBUST`, `ISP_V9_*`, `ISP_ACCEL_BSUM0` …) |
| `isp_fw/test_host/test_isp_sw.c` | ROBUST 표준 설정 56 run + K = 1 drop 2 run, page별 cand까지 Golden expected와 비교. 규칙 손 계산 값 (`test_golden.py`와 같은 숫자) |

- 나눗셈, `mulh` 없음 (`check_image.py` 통과). 중앙값은 2–4개는 합 − 최소 − 최대, 16개는 삽입 정렬
- 비용 (실제 core, simulation): SW_ISP ROBUST ≈ 178 cycle / sample (ADAPTIVE 146). HW_ISP t_proc (STAT 4 pages): FIXED 3,749 / ADAPTIVE 4,845 / ROBUST 8,665 cycle per page. ROBUST − ADAPTIVE = pass 1개 (1,024) + firmware 약 2,800 (`BSUM` 16 read, `v9_locations`, `LOC_DATA` 64 write, `LSUM` read, 선택)
- `fw/baseline_sw`는 `-DISP_SW_NO_ROBUST`로 build한다 (MS1 baseline에는 V9 code가 없다)

- `t_dev`: `COUNTER_RST` (검사 통과 직후) → END 직전 read
- `t_tx`: `frame_begin` (read) → `frame_end` (UART가 마지막 bit까지 다 보낸 뒤 read)의 합. UART status는 register를 한 번 거친 값이라 "두 번 연속 tx ready"를 끝으로 본다

### T5.4 register 순서 checklist (I2 4절, I3 2절) — `isp_hw.c`

| 순서 | SPEC | code |
|---|---|---|
| 1 | 모든 DETECT 시작: `FLASH_CTRL = CLOSE_PAGES` | `main.c cmd_detect → hw_close_pages()` |
| 2 | `CTRL = RESET` (TAU, COEF 유지) | `hw_begin()` |
| 3 | [ADAPTIVE] `CTRL = ARM_STATS` → DMA page → BUSY = 0 대기 → `STATUS.DONE` 대기 | `hw_detect_page()` → `dma_page()` |
| 4 | DMA page: `LEN = 1024`, `SRC = ADDR_FLASH + page × 4096`, `DST = 0`, `REG0 = EN \| PSEL` | `dma_page()` |
| 5 | `tau = tau_from_sum(SUM, K)` (SW_ISP와 같은 함수) / FIXED는 요청의 tau | `hw_detect_page()` |
| 6 | `TAU = tau` (매 page, 두 mode) → `CTRL = ARM_DETECT` → DMA → BUSY = 0 → DONE | `hw_detect_page()` |
| 7 | `while EVCNT > 0: EV_POS, EV_PEAK, CTRL = POP` | `pop_all()` |
| 8 | 마지막 page: `CTRL = FLUSH` → pop | `hw_detect_page(last)` |
| 9 | drop = `DROP` (RESET 이후 누적) | `hw_drop()` |

### Memory (64 KB main memory)

| 영역 | 크기 |
|---|---|
| code + rodata | 약 6 KB |
| `proto_rx` (WRITE payload 최대 4100) | 4.1 KB |
| page buffer (history 16 + 2048 sample) | 4.1 KB |
| y buffer (2048 × int32) | 8 KB |
| event buffer, context | 1 KB |
| stack | `0x1001_0000`에서 아래로 (linker script가 4 KB 이상 남는지 검사) |

### Simulation에서 잰 값 (실제 core, STAT)

| | cycle / page | 비고 |
|---|---|---|
| HW_ISP ADAPTIVE | ≈ 4,810 | tR 2,500 + 2 × 1,024 + driver ≈ 260 |
| HW_ISP FIXED | ≈ 3,720 | tR 2,500 + 1,024 + driver |
| SW_ISP | ≈ 300,000 | ≈ 146 cycle / sample (c_sw, E1에서 board로 다시 잰다) |
| HOST | ≈ 9,700 + UART | tR + 1,024 word load |

## 4. Board에서

```
 python fw/tools/load_hex.py --port COMx fw/isp_fw/build/isp_fw.hex --run   (또는 수업 loader + j 10000000, terminal 닫기)
 cd host
 python -m isp.run load   --port COMx --set STAT
 python -m isp.run detect --port COMx --set STAT --exec HW --mode ADAPTIVE --k 4
 python -m isp.run detect --port COMx --set STAT --exec SW --mode ADAPTIVE --k 4 --npages 4
 python -m isp.run exp E4 --port COMx --no-load
```

## 5. T5.0 baseline (`baseline_sw/`, MS1)

- **원래 P03 bitstream**에서 돈다 (UART, counter, main memory만 씀). STAT의 앞 8 page (= 32 KB, `SPEC/QUESTIONS.md` Q8)와 coefficient를 `build/stat8.h`로 넣는다 (`gen_stat8.py`, vectors 필요)
- 같은 I1 protocol: PING, SETCOEF, DETECT HOST / SW_ISP (`start + npages ≤ 8`). HW_ISP → BAD_PARAM, WRITE / READ → BAD_OP. coefficient는 부팅 때 이미 설정됨
- 그래서 host 쪽은 P6 code 그대로: `python -m isp.run exp E1 --port COMx --no-load` → `results/E1_i1fw.csv`, `E1_summary.csv`
- SW_ISP는 `isp_fw/isp_sw.c`를 그대로 써서 bit-exact (sim: 8 page, 10 event, expected와 같음)

## 6. Test 결과

| Test | 결과 |
|---|---|
| `test_host` (PC, isp_sw.c) | STAT / NONSTAT × 표준 설정 + drop vector, 68 / 68 PASS |
| `tb_soc_isp` (실제 core, Verilator) | HW_ISP 6 설정 (npages 1, 4, drop 포함), SW_ISP 3, HOST 2, WRITE / READ, ERR 전부 (BAD_OP, BAD_LEN ×4, BAD_RANGE ×5, BAD_PARAM ×7) PASS |
| `tb_soc_isp +BASELINE=1` | T5.0: SW_ISP 8 page, HOST, 오류 응답 PASS |
