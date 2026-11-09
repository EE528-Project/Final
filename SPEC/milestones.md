# Milestones (주장 단위)

> milestone = **"무엇을 보여줬나"** 하나 + 그 증거 하나. 내부 완료 목표 **12/5** (공식 final 12/16). Proposal PPT 마무리 11/14 (토), 발표 11/18.

| ID | 주장 | 증거 | 실험 | 목표 |
|---|---|---|---|---|
| **MS1** | data movement가 bottleneck이다 (SW 측정) | 표: B_L, R_D,SW, R_H, T_host, T_SW-ISP | E1 | **11/13** (PPT 11/14, proposal 11/18) |
| **MS2** | 수식이 측정을 예측한다 | 예측 곡선 + 측정점 | E2, E8, E10 | 11/13 초안, 12/5 확정 |
| **MS3** | in-storage detection이 bit-exact로 동작한다 | 설정별 pass 표 (sim + board) | E3 | 11/28 |
| **MS4** | HW ISP가 Host, SW ISP보다 빠르다 | 막대그래프 | E4, E9 | 12/1 |
| **MS5** | k 하나로 예측 가능한 accuracy–speedup Pareto front | F1 vs speedup 그림 | E5 | 12/5 |
| **MS5b** | noise가 바뀌어도 ADAPTIVE는 P_FA를 유지한다 | 구간별 P_FA,ev 그림 | E6 | 12/5 |
| **MS6** | link가 빨라지면 ISP가 지는 구간이 있다 | B_L vs speedup 그림 | E7 | 12/5 |

- MS6: 높은 baud가 동작하지 않으면 측정점은 115200 하나 + 예측 곡선으로 보이고 그 사실을 slide에 적는다
- SW ISP가 E1에서 지면 MS1 문장은 "SW is too slow to compute in-storage → HW is required"로 바뀐다

```
 11/10 -- 11/13 -- 11/14 -- 11/18 ------- 11/28 ---- 12/1 ---- 12/5 ------- 12/16
          MS1      PPT      proposal      MS3        MS4       MS5, MS5b    final
          MS2 draft done                                       MS6, MS2
```
