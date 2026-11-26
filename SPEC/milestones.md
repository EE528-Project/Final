# Milestones (v2, 2026-11-24)

> **v2 제안 (HJJ, LJH 합의 전, Q20).** v1 (MS1–MS7, 2026-11-10)은 `archive/v1-1110/milestones.md`.
> 두 줄로 나눈다: **수업 milestone** (날짜는 v1 그대로, 내용은 Q15 합의 반영)과 **논문 milestone** (ESL 투고용, 실험은 `experiments.md` v2).

## 1. 수업 milestone

| ID | 주장 | 증거 | 상태 | 날짜 |
|---|---|---|---|---|
| MS1 | radio (link)가 병목이다 | v1 E1, S1 (raw 전송 시간의 99.8 %가 radio) | 끝남 | 11/13 |
| MS2 | 시간 model이 측정을 예측한다 | v1 E2, E8, E10, S1 | 끝남 (12/5 final 자료에서 재확인) | 12/5 |
| MS3 | in-storage detection이 bit-exact로 동작한다 | v1 E3 (합성 256 / 256), S1 board (140 / 140) | 결과 있음, 자료 정리만 | 11/28 |
| MS4 | **HW ISP는 core의 일을 줄여 energy를 아낀다** (Q15: "빠르다"가 아님) | v1 E10 (core 일 약 119배 감소, 깨어 있는 시간 약 42배), energy 추정 (≥ 26배), 속도는 결과로만 | Q15 합의, 자료 반영 필요 | 12/1 |
| MS5 | k 하나가 recall과 보낸 byte를 함께 정한다 | v1 S1 k sweep + v2 X2 곡선 | X2로 갱신 | 12/5 |
| MS5b | 잡음이 바뀌어도 threshold가 따라간다 | v1 E6 + v2 X2 step FA | X2로 갱신 | 12/5 |
| MS6 | link가 빨라지면 이득이 사라지는 구간이 있다 | v1 E7 | 끝남 | 12/5 |
| MS7 | sensor node 신호에서 1단으로 작동한다 | v2 X2 (7종), X5 (ECG 2단) | **새 지표로 다시** | 12/5 초안, 12/16 final |

## 2. 논문 milestone (ESL)

| ID | 내용 | 실험 | 날짜 |
|---|---|---|---|
| PM1 | 방향과 실험 규칙 고정 (v2 방향 동의 11/24, v2.1 규칙 11/26, Q22) | – | 11/26 |
| PM2 | 근거 자료: NAND 동작, 2단 구조 문헌, data 목록과 split | X0a, X0b, X1 | 11/26 |
| PM3 | 창 크기, align, warm-up 결과 (Fig. 4), 설계에 안 쓴 data (X1b) | X3, X1b | 11/30 |
| PM4 | 1단 비교와 energy (Fig. 3, Table I) | X2, X4, X6, X7 | 12/3 |
| PM5 | ECG 2단 (Table I 아래 두 행) | X5 | 12/6 |
| PM6 | 원고 v2 완성 (placeholder 제거, 4쪽) | – | 12/10 |
| PM7 | 교수님께 수정본 | – | 12월 중순 |

```
 11/25 PM1 - 11/26 PM2 - 11/28 MS3 - 11/30 PM3 - 12/1 MS4 - 12/3 PM4 - 12/5 MS5-7 - 12/6 PM5 - 12/10 PM6 - 12/16 final
```

- 수업 final 발표 (12/16)는 논문 v2와 같은 framing (범용 1단, read path)을 쓴다. slide는 영어
