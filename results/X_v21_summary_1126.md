# SPEC v2.1 실험 결과 정리 (2026-11-26, HJJ)

> 규칙은 `SPEC/experiments.md` v2.1 (commit `d10bf59`, 결과 전에 고정). code `host/exp2/`, 결과 `results/X*`.
> 숫자는 모두 held-out (LOGO / LOSO) 기준. energy는 datasheet 추정.

## 한 줄 결론

**PACT는 byte를 더 적게 보내지 않는다.** 신호마다 tuning한 running mean/dev와 같거나 약간 못하다. 대신 (1) 모르는 신호에 knob 하나로 가장 좋은 범용 검출기 수준이고 (2) page 창이 정확도를 잃지 않으며 (3) 짧은 query에서 warm-up 읽기가 없고 (4) ECG에서는 event 목록만으로 Pan-Tompkins 수준이다. 논문 주장은 C4 ("적게 보낸다")를 "같은 수준"으로 내리고, 일반성과 warm-up 없음, HW 크기를 중심으로 다시 쓴다.

## X0a NAND datasheet (`results/X0a_nand.csv`, `X0a-nand-notes.md`)

- 7개 칩 모두 tR 1번 뒤 page register (cache)를 column 주소를 바꿔 여러 번 출력할 수 있다. 문장으로 명시된 것은 Winbond W25N01GV, Micron parallel 2종. 나머지 SPI (Micron, GigaDevice, Macronix)는 명령 정의로 암시
- 기본값 (SPI 2 KB, ECC on): E_tR = 3.7 µJ, e_o = 0.95 nJ/B (v2의 0.54 nJ/B는 1.8 V 200 MB/s 칩 값이라 1.8–3배 낮았음)
- SPI NAND page는 2 KB (일부 4 KB). 우리 page (4 KB = 2,048 sample)는 SPI 2 KB 칩의 page register보다 크다
- e_sram = 1.25 pJ/B (Horowitz ISSCC 2014, 45 nm)
- Winbond는 BUF = 1 mode여야 CS# 뒤에도 buffer가 남는다 (기본 BUF = 0)

## X0b 문헌 (`X0b-literature.md`)

- 기존 인용 4개 (Allen, Quiroga, Rohling, Pan-Tompkins) 정확. Quiroga 저자명만 "R. Quian Quiroga"로 수정
- 2단 구조 직접 근거: Withers 1998 (trigger가 "subsequent processing by automatic and/or expert interpretation"을 위해 구간을 고름)
- host 2단 근거: Barrett 2014 (Zio patch를 회수해 시설에서 분석), Rizk 2007 (implant가 spike 파형을 보냄)
- 다시 묻기 근거: Ross 2019 (지진 archive 전체에 template matching, event 10배), Hannun 2019 (저장된 Zio 기록을 DNN으로 재분석)
- radar에서 CFAR 뒤 분류는 확인된 출처가 없어 2단 예로 쓰지 않는다. MEMS는 ADXL362 datasheet

## X2 1단 비교 (`results/X2_report.md`, `fig_X2.png`)

- PACT float는 golden과 7종 F1 차이 ≤ 0.0009 (검증 통과)
- **종별 knob (LOGO), byte 예산 ρ ≤ 2의 recall (7종 평균):** MAD 0.961, running 0.957, PACT 0.944, OS-CFAR 0.940, CA-CFAR 0.938, fixed 0.900, STA/LTA 0.893. 종별 R95에서 bytes도 running이 대부분 종에서 PACT보다 작다 (예: 지진 5.11 vs 7.52 %, 음향 6.23 vs 11.04 %)
- **paired test (group 74개, Holm):** running − PACT = +0.009 (p = 0.049, running이 나음), STA/LTA −0.012 (p = 0.04, PACT가 나음), 나머지는 유의차 없음
- **공통 knob (LOSO, 모르는 신호):** byte 예산에서 평균 recall PACT 0.874, sliding PACT 0.872, running 0.873, OS-CFAR 0.814, CA-CFAR 0.812, MAD 0.740, fixed 0.652, STA/LTA 0.640. R95 공통 knob은 PACT가 7종 모두 0.95 이상, running은 진동 0.927, 지진 0.946
- **ablation:** sliding PACT ≈ PACT (차이 0.000, p = 0.71) → page에 맞춘 창이 정확도를 잃지 않는다. page MAD는 공통 knob에서 6종 R 미달 → 기저선 후보 추정기가 성능을 만든다
- ECG 계열은 모든 검출기가 raw의 약 45 % (ρ ≈ 1): 박동이 page당 7.3개라 창만으로 정해진다
- D0 (고정 τ를 trial마다 정답으로 고름)의 R95 bytes: ECG 45.9, 잡음 8.7, EEG 14.4, 지진 6.4, 음향 7.2, 진동 7.0 %

## X2 step FA (`results/X2_nonstat.md`)

- 미리 정한 규칙 (NONSTAT-R에서 recall ≥ 0.95, bytes 최소)은 k를 grid 아래 (1.75)로 밀어 bytes가 60 % 안팎이 되고, step FA는 fixed 8.6, CA-CFAR 13.7, PACT 15.5, running 27.4, STA/LTA 37.2. **이 운영점은 의미 있는 비교가 아니다** (잡음 ×2 구간에서 pulse가 2.5σ라 recall 0.95를 맞추려면 threshold를 크게 낮춰야 함). 규칙 설계 실수로 기록하고 논문에는 쓰지 않거나 고정 k 비교를 보조로 둔다 (CHANGELOG)
- page 경계에 맞춘 step (NONSTAT)에서 PACT 11.8, 무작위 위치 (NONSTAT-R) 15.5: review 지적대로 정렬된 step은 PACT에 유리했다

## X3 창 크기, align, energy (`results/X3_acc.md`, `X3_energy.md`)

- **정확도:** W ≥ 1,024에서 거의 같다 (ρ ≤ 2 recall 0.940–0.946), W = 512만 약간 낮다 (0.935). offset (align 여부)은 정확도에 영향 없음. → 창 크기는 정확도가 아니라 system 비용으로 정한다
- **energy (SPI 2 KB, W = 2,048 sample = 4 KB):**

| query page 수 | 3 pass 다시 읽기 | 1 pass + buffer | 어긋난 창 + buffer | running w = 0 | w = 1 | w = 2 |
|---|---|---|---|---|---|---|
| 1 | 33.9 µJ | 11.3 | 22.6 | 11.3 | 22.6 | 33.9 |
| 4 | 135.5 | 45.2 | 56.5 | 45.2 | 56.5 | 67.7 |
| 64 | 2,168 | 724 | 735 | 723 | 734 | 745 |

- 3 pass 다시 읽기가 buffer보다 이기려면 출력 energy가 1.88 pJ/B 아래여야 한다. 실제 칩은 그보다 300–1,300배 크다 → **"buffer 없음"은 energy 이득이 아니다.** 면적 (SRAM 0)으로만 말한다. 3 pass를 쓰려면 창이 page register보다 작아야 한다 (SPI 2 KB면 W ≤ 1,024 sample)
- **align의 system 이득:** 1-page query에서 어긋난 창은 2배 (22.6 vs 11.3 µJ), warm-up 1 page running도 2배. 64 page query에서는 1.5 %. 즉 **page-local의 energy 이득은 짧은 query에서만 크다**
- 창 크기: buffer 방식 energy는 W와 무관, 필요한 SRAM만 2W byte로 늘어난다

## X5 ECG (`results/X5_report.md`, `X5_pt_repro.md`, `fig_X5.png`)

- Pan-Tompkins Python 재현 (43 record, 30분, 5분 뒤부터, ±150 ms): Se 99.37 %, +P 99.70 % (원문 99.75 / 99.54). 목표 99.5 %에 Se가 약간 못 미침. filter 시작 transient를 학습 구간에서 빼는 수정 1번 (버그 수정)
- **PACT event 목록만 (k = 2.5):** Se 99.69 %, +P 99.34 %, 목록 bytes ≈ raw의 1.4 % → node의 Pan-Tompkins (99.37 / 99.70, 1.41 %)와 같은 수준
- A2' (event + 창 → host PT): Se 97.8–98.3 %, bytes 46–48 %. 창이 끊겨 PT가 손해. **무손실 압축 raw는 51.5 %**라 창 전송과 거의 같다 → ECG에서 창 전송은 이득이 없다
- A1' (host 적응 threshold): Se 84 % (구현한 host 규칙이 PACT 출력과 맞지 않음, 개선 여지)
- energy (f / q 곡선)는 X4 (LJH, firmware cycle)가 필요해 아직 안 함

## X6 일관성 (`results/X6_consistency.md`)

- 15 sample filter history를 읽는 경우 (30 B), warm-up 없이 one-page query와 whole-log 일치: **PACT 98.8 %**, OS-CFAR 92.8, MAD 92.1, CA-CFAR 87.7, running 83.6, fixed 69.7, STA/LTA 46.5 %
- 99 %에 필요한 warm-up: running 2 page (98.9 % at 1), STA/LTA 2 page. MAD, CFAR는 centered 창이라 뒤 sample이 필요해 warm-up으로 99 %에 못 감 (96 % 안팎)
- filter history 없이 (지금 HW처럼 filter를 0에서 시작): PACT 80.7 %, ECG 계열에서 page 첫머리 거짓 event (Q23)

## 설계 개선 pilot (11/26, 결과를 본 뒤의 설계라 사전 등록 아님)

- **PACT-1P:** page register를 1번만 읽는다. 읽는 동안 block 16개의 moment (Σy, Σy²)와 block마다 local maximum 상위 K = 4개 (= 64개, 지금 FIFO 깊이)를 둔다. page가 끝나면 firmware가 기저선 후보 5개를 block 평균으로 만들고, 후보마다 squared residual을 moment로 **정확히** 계산해 c*를 고르고, scale을 정한 뒤 후보 peak 중 넘는 것만 event로 낸다. page buffer 없음, 상태 없음, pass 1번
- 후보 64개로 줄여도 정확도 손실 없음 (3 pass robust판과 소수 셋째 자리까지 같음, K = 8도 같음)
- scale 두 가지 (같은 moment에서 mode bit로):
  - pooled (page 전체 residual의 RMS): **공통 knob byte 예산 recall 0.891** (PACT 0.874, running 0.873, 가장 좋음), 종별 0.947
  - median (block std의 median, event에 강함): **종별 knob recall 0.969** (MAD 0.961, running 0.957, PACT 0.944, 가장 좋음), EEG 0.916 (PACT 0.731), 공통 knob 0.740
- energy (SPI 2 KB, 1 page): 1 pass = 11.3 µJ (지금 3 pass 33.9 µJ의 1/3), buffer 방식과 같은데 SRAM 4 KB 대신 후보 64개 (약 400 B)
- 주의: 같은 data로 설계를 고른 것이라 설계에 안 쓴 data (X1b)로 검증해야 주장할 수 있다. HW는 Σy² 누산 (block당 40 bit), 후보 정렬기 (block당 4개), firmware의 sqrt / median이 필요 (RTL 변경, LJH)

## 논문 / SPEC에 반영할 것

1. C4: "적게 보낸다" → "모르는 신호에 knob 하나로 가장 좋은 범용 1단 수준, 신호마다 tuning한 running과 같은 수준" (정직하게)
2. C6: "buffer 없음" = 면적. page-local energy 이득 = 짧은 query
3. C5: ECG에서 창 전송 이득 없음. 대신 "PACT 목록만으로 PT 수준" 결과를 쓴다
4. step FA 운영점 규칙은 실패로 기록
5. one-page query는 15 sample filter history를 읽어야 한다 (30 B, HW 변경 필요 여부는 LJH와)

## energy: 1단 없음 vs 1단 (`results/X2_energy.md`, datasheet 추정, SPI 2 KB, BLE)

| 64 page query, 7종 평균 | bytes % | recall | radio | read | 계산 | 합계 (mJ) | raw 대비 |
|---|---|---|---|---|---|---|---|
| raw 전송 | 100 | 1 | 30.2 | 0.72 | – | 30.9 | 1.0× |
| 무손실 압축 | 59.6 | 1 | 18.0 | 0.72 | 미포함 | 18.7 | 1.7× |
| running (D2) | 18.2 | 0.873 | 5.48 | 0.72 | 미포함 (X4) | ≥ 6.2 | 5.0× |
| CA-CFAR | 17.0 | 0.812 | 5.14 | 0.72 | 미포함 | ≥ 5.9 | 5.3× |
| PACT firmware | 17.6 | 0.874 | 5.31 | 2.17 | 3.61 | 11.1 | 2.8× |
| PACT HW | 17.6 | 0.874 | 5.31 | 2.17 | 0.03 | 7.5 | 4.1× |

- 신호별 PACT HW vs raw: ECG 1.9×, NSTDB-ECG 2.0×, EEG 4.6×, 잡음 7.8×, 음향 8.9×, 진동 9.2×, 지진 9.3×. vs 무손실: ECG 1.0×, 나머지 3.1–7.1×
- **지금 3 pass PACT는 1단끼리 비교에서 energy 손해** (읽기 3배). 1 pass 설계면 읽기 0.72로 약 6.1 mJ, running과 같은 수준이고 1-page query에서는 running보다 작다 (약 95 vs 108 µJ)
- baseline의 firmware 계산은 X4 (LJH) 측정 대기

## X1b 설계에 안 쓴 data 검증 (11/27, `results/X1b_report.md`, 규칙 c92aa18)

- data: SVDB ECG 78 record (128 Hz, ambulatory ECG), Leicester simulated spike (24 kHz, implant 신경 기록). 둘 다 저전력 node가 모으는 신호
- **판정: PACT-1P, 지금 PACT 모두 "못 미침".** 운영점 (ii)에서 SVDB P1m 0.299 vs MAD 0.906, spike 0.273 vs CA-CFAR 0.289
- 설계 7종에서 고른 공통 knob은 어떤 검출기에서도 새 신호 종류로 옮겨 가지 않는다 (recall 0.01–0.91, ρ < 1) → "모르는 신호에 knob 하나" 주장은 뺀다
- X1b에서 knob을 고른 보조 (oracle): spike에서 STA/LTA 0.906, running 0.85, PACT 0.79, P1m 0.73–0.83. SVDB는 모두 0.98
- spike 정답은 파형 시작 시각이라 ±36은 빡빡했고, 미리 정한 보조 ±72로도 결론은 같음
- **남는 PACT의 차별점:** history 없음 (one-page 일관성 98.8 % vs 최대 92.8 %, 짧은 query에서 warm-up 읽기 없음), 작은 HW. 정확도는 범용 검출기와 비슷하지만 더 낫지 않다
- 펀치라인 수정: "Any page, no history: ... answers any page range like the whole log, at the accuracy of generic triggers, and cuts node energy 2–9× against shipping the log."
- 실험은 이제 2 process로 제한 (`host/exp2/_jobs.py`)

