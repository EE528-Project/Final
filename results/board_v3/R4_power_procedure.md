# R4: board 전력 측정 절차 (2026-11-30, 측정은 HJJ)

목표: 논문의 에너지 숫자가 전부 모델 값이라는 지적에, board에서 잰 값 하나를 더한다. board 전체 전력 (USB 입력)을 phase별로 재고, **idle 대비 증가분**만 그 phase의 일로 본다. FPGA prototype의 값이라 ASIC 추정과 직접 비교하지 않는다.

## 준비물

- USB 전류계 (USB-A inline, 전압 / 전류 표시; PC logging이 되면 더 좋다)
- Arty A7-100T, micro-USB cable (J10), PC
- 새 bitstream (lookback KEEP bit 포함): `~/pact_build/hw/vivado/EPIC_RV_FPGA_final/EPIC_RV_FPGA_final.runs/impl_1/FPGA_TOP.bit` (또는 build 뒤 복사본 `FPGA_TOP_baud115200.bit`)

## 연결

```
  PC USB port (뒷면, hub 쓰지 않기) --> USB 전류계 --> micro-USB cable --> Arty J10
```

- Arty의 전원 jumper JP3는 USB (기본값). 다른 USB 장치 (Pmod 등)는 빼 둔다
- 측정 중에는 board와 cable을 건드리지 않는다

## 순서

1. bitstream 올리기: `openFPGALoader -b arty_a7_100t <bitstream>`
2. 기록 시작 (repo root에서):
   ```
   python fw/tools/power_run.py record --port /dev/serial/by-id/usb-Digilent_Digilent_USB_Device_210319BE1CAC-if01-port0
   ```
   - program을 올리고 (`hw/sw/build/power_loop.hex`), 5초 쉰 뒤 phase 5개 × 30초를 3번 돈다 (약 8분)
   - phase: 0 idle (core만 돎), 1 accelerator PACT, 2 accelerator running mean (L = 0), 3 running mean lookback L = 2, 4 firmware PACT
   - 화면에 `POWER <rep> <phase> START / END`가 시각과 함께 나온다. 결과: `results/board_v3/R4_power_phases.csv`
3. 전류계 읽기: phase마다 중간 (START 뒤 10–20초)의 안정된 값을 읽는다 (logging이 되면 phase 시간대의 평균). 아래 형식으로 저장:
   ```
   results/board_v3/R4_power_meter.csv
   rep,phase,volts,milliamps
   0,0,5.08,312
   0,1,5.08,318
   ...
   ```
   (rep 0–2, phase 0–4, 15줄)
4. 분석: `python fw/tools/power_run.py analyse --meter results/board_v3/R4_power_meter.csv` → `results/board_v3/R4_power.md` (phase별 board mW, idle 대비 증가, page당 µJ)

## 해석과 주의

- 전류계 분해능이 1 mA면 5 V에서 5 mW다. Vivado 추정은 design 전체 dynamic 45 mW (page 하나의 활동 3,122 cycle 동안 2.8 µJ)라 accelerator 증가분이 분해능 근처일 수 있다. 3번 반복의 범위가 증가분보다 크면 "분해능 아래"로 정직하게 쓴다
- idle도 core는 돈다 (sleep 없음). 증가분 = accelerator + DMA + flash emulation BRAM + core polling 차이
- 온도에 따라 static 전력이 조금씩 변하므로 rep마다 그 rep의 idle을 기준으로 뺀다
- 결과를 보내 주시면 (또는 csv를 repo에 두시면) v4 원고의 Table II와 deck에 넣는다
