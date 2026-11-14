# Milestones (주장 단위)

> milestone = **"무엇을 보여줬나"** 하나 + 그 증거 하나. 내부 완료 목표 **12/5** (공식 final 12/16). Proposal PPT 마무리 11/14 (토), 발표 11/18.
>
> **기준은 실제 data다 (`00` 0.0).** 모든 milestone의 주 증거는 실제 data 10종 (9개 출처, S1)에서 낸다. 합성 data (STAT, NONSTAT)는 잡음과 정답을 정확히 아는 **통제 실험**으로, 식이 맞는지와 구현이 같은지를 따로 확인하는 데만 쓴다. 통제 실험만으로 milestone을 완료하지 않는다.

| ID | 주장 | 주 증거 (실제 data) | 통제 실험 (합성) | 실험 | 목표 |
|---|---|---|---|---|---|
| **MS1** | data movement가 bottleneck이다 | 10종의 전송량: HOST는 raw 전부, ISP는 event만 (종별 α). HOST 시간은 data와 무관 (raw 크기로 정해짐) | E1: STAT로 B_L, R_D,SW, R_H, T_host, T_SW-ISP 측정 (P03 board) | S1, E1 | **11/13** (PPT 11/14, proposal 11/18) |
| **MS2** | 수식이 측정을 예측한다 | 시간 model이 10종 board 실행의 T_e2e를 event 수만으로 예측. false alarm 수는 같은 trial 앞 절반으로 1회 보정한 뒤 뒤 절반을 예측 | E2, E8, E10: Gaussian 잡음에서 식 그대로 (보정 없이) | S1, E2, E8, E10 | 11/13 초안, 12/5 확정 |
| **MS3** | in-storage detection이 bit-exact로 동작한다 | 10종 board 실행 (종마다 trial 0, HW_ISP)이 Golden과 같다 | E3: STAT, NONSTAT × 표준 설정 × {SW_ISP, HW_ISP}, sim + board | S1, E3 | 11/28 |
| **MS4** | HW ISP가 Host, SW ISP보다 빠르다 | 10종 board 실행의 T_e2e: HW_ISP vs HOST (raw), 종별 speedup | E4, E9: STAT 64 page, 세 실행 위치 × 세 방식 | S1, E4, E9 | 12/1 |
| **MS5** | k 하나가 정확도와 전송량을 함께 정한다 | 10종에서 k sweep: 종별 F1 vs α (전송량) 곡선. 어느 종에서나 k가 같은 방향으로 둘을 바꾼다 | E5: STAT k sweep, 예측 곡선과 측정점 (Pareto front) | S1, E5 | 12/5 |
| **MS5b** | 잡음이 바뀌어도 threshold가 따라간다 | 잡음이 시간에 따라 변하는 종 (NSTDB 잡음, 환경음)에서 ROBUST가 정답으로 고른 고정 τ보다 높다 | E6: NONSTAT 구간 (×1, ×2, ×0.5, ×1)별 P_FA,ev, FIXED vs ADAPTIVE | S1, E6 | 12/5 |
| **MS6** | link가 빨라지면 ISP가 지는 구간이 있다 | 10종의 α 범위로 그린 예측 곡선 (B_L vs speedup). 측정점은 115200 baud의 10종 board 실행 | E7: STAT baud sweep (동작하는 baud만) | S1, E7 | 12/5 |
| **MS7** | 실제 data에서 하나의 규칙 (ROBUST)과 k 하나로 작동한다 | dumbbell: 10종 F1, 정답을 보고 고른 고정 τ (상한) vs ROBUST (모든 종에 같은 k) vs ADAPTIVE. 기준선: 상한과 0.10 이내 | (없음: 정확도는 실제 data로만 주장) | S1 | 11/18 초안 (proposal), 12/5 확정 |

- 실제 data 10종: real events 4종 (ECG, ECG + 전극 잡음, Kepler 보정 / 원시)과 real noise + injected pulses 6종 (NSTDB 잡음, EEG, 지진파, 환경음, 진동, 중력파). 발표에서는 항상 이 구분을 함께 적는다
- board 실행은 종마다 trial 0 (미리 정한 규칙, Q14). Golden은 259 trial 전부
- MS1: SW ISP가 E1에서 지면 MS1 문장은 "SW is too slow to compute in-storage → HW is required"로 바뀐다
- MS6: 높은 baud가 동작하지 않으면 측정점은 115200 하나 + 예측 곡선으로 보이고 그 사실을 slide에 적는다
- MS7: k를 종마다 정답으로 고른 결과 (0.05 이내)는 참고로만 쓰고 "튜닝 없이"라고 하지 않는다 (`00` 적용 범위)

```
 11/10 -- 11/13 -- 11/14 -- 11/18 ------- 11/28 ---- 12/1 ---- 12/5 ------- 12/16
          MS1      PPT      proposal      MS3        MS4       MS5, MS5b    final
          MS2 draft         MS7 draft                          MS6, MS2, MS7
```
