# host/baseline — MS1 baseline 측정 (T6.0, LJH)

MS1 (E1) 와 MS2 초안 (E2, 8 page)은 **P03 그대로의 board**에서 `fw/baseline_sw` firmware로 잰다. 측정과 CSV는 HJJ의 `isp.run`이 그대로 하고, 이 folder는 P03 board에 필요한 연결 설정만 더한다.

## 순서

```
 1. P03 bitstream program, SW1 아래 (TEST_BIOS = 0), BTN0 -> "epic>"
 2. fw/baseline_sw/build/baseline_sw.hex 적재 -> j 10000000
      python fw/tools/load_hex.py --port COMx fw/baseline_sw/build/baseline_sw.hex --run
      (또는 수업 loader script)
 3. cd host
    python baseline/run2stop.py exp E1 --port COMx --no-load
    python baseline/run2stop.py exp E2 --port COMx --no-load --npages 8
    python -m isp.plots MS1
    python -m isp.plots MS2
```

- `--no-load`: P03 board에는 flash가 없고 8 page는 firmware 안에 들어 있다
- 결과: `results/E1_i1fw.csv`, `results/E1_summary.csv`, `results/E2_time.csv`, `results/fig_MS1.png`, `results/fig_MS2.png`
- T5.0 Done when: E1의 SW 줄이 모두 `bitexact 1`

## 왜 `run2stop.py` (2 stop bit)인가

P03의 UART receiver는 stop bit가 **끝나야** IDLE로 돌아간다. board의 USB UART (FTDI, 115,385 baud)가 FPGA (115,207 baud)보다 조금 빨라서, byte가 붙어서 오면 다음 start bit가 그 전에 시작하고 receiver가 이를 놓친다. 그러면 byte 안의 다른 1 -> 0 edge를 start로 잡아 byte가 깨진다 (2026-11-12 board: PING `a5 01 00 00` -> `a5 40 00`). PC가 stop bit를 2개 보내면 byte 사이에 idle 1 bit가 생겨 문제가 없다.

- 바뀌는 것은 PC -> board 방향의 짧은 request뿐이다. board -> PC (RAW, EVENTS)는 그대로라 시간 측정에 영향이 없다
- final SoC는 receiver를 고쳤다 (`uart_receiver.v`, stop bit 가운데에서 IDLE). 거기서는 보통의 `python -m isp.run`을 쓴다 (`SPEC/QUESTIONS.md` Q9)

## 참고: SW_ISP의 약 19 ms 차이

Windows FTDI driver의 latency timer (기본 16 ms)가 짧은 응답을 늦게 넘긴다. 장치 관리자 → 포트 → USB Serial Port (COMx) → 속성 → Port Settings → 고급 → Latency Timer = 1 ms로 바꾸면 줄어든다. HOST는 32 KB가 계속 흐르므로 영향이 거의 없다.
