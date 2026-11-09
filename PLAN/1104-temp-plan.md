# 임시 Plan (Team 16)

> **상태:** 임시안. 주제(SSD ISP)와 역할이 확정되면 고친다.
>
> **목표:** 11/18 proposal에서 "topic + approach + SW baseline"을 5분 안에 보여준다.
> 제출: `proposal_16.pdf`, **11/18 10:00까지** (11/17에 미리 업로드)
>
> **발표와 slide는 모두 영어.** 5분을 넘긴 내용은 채점하지 않는다.

아이디어 자세한 내용: [IDEA/HJJ/README.md](../IDEA/HJJ/README.md) · [proposal](../IDEA/HJJ/proposal/proposal.md) · [plan](../IDEA/HJJ/plan/plan.md)

---

## 1. 무엇을 하나

| 항목 | 내용 |
|---|---|
| Topic | In-Storage Signal Detection: SSD 안에서 matched filter로 event만 골라 host로 보낸다 |
| Punchline | "We don't compute faster. We move less." |
| Contribution | threshold τ 하나가 accuracy와 speedup을 함께 정한다. 이를 예측하고 측정한다 |
| Platform | Arty-A7 100T 위의 "tiny SSD" (P3 SoC + flash emulator + detection accelerator) |

---

## 2. Proposal까지 (11/4 → 11/18)

| 기간 | 할 일 | 담당 |
|---|---|---|
| 11/4–11/6 | 주제 확정, 역할 확정, TA에게 주제 적합성 질문 | 전원 |
| 11/5–11/7 | synthetic data 생성 (noise + pulse, ground truth) | [ ] |
| 11/6–11/10 | SW matched filter (RISC-V C, cycle counter 측정) | [ ] |
| 11/6–11/10 | host Python: 같은 detection + UART 수신 시간 측정 | [ ] |
| 11/8 | slide 초안, 예측 그래프 2개 | [ ] |
| 11/11–11/13 | baseline 측정 → slide 6 채우기 | [ ] |
| 11/14–11/16 | 영어 script 다듬기, 영어 리허설 2회 (5분 timer) | 발표자 |
| 11/17 | PDF export, 업로드 | [ ] |

---

## 3. Proposal 이후 (11/18 → 12/16)

| 기간 | 할 일 | 결과 |
|---|---|---|
| 11/18–11/24 | flash emulator (BRAM + wait state), UART command protocol | |
| 11/25–12/01 | `READ` 경로, `ISP_TOPK` (P3 sorter 재사용) | **최소 demo** |
| 12/02–12/08 | matched filter accelerator + DMA, SW ISP 버전 | |
| 12/09–12/15 | τ와 link speed sweep, 예측과 비교, demo 준비 | Figure 1·2 |
| 12/16 | Final 발표 | |

---

## 4. 역할 (임시)

| 역할 | 하는 일 | 사람 |
|---|---|---|
| HW | flash emulator, accelerator, DMA 연결 | [ ] |
| SW / firmware | RISC-V C code, command loop, host script | [ ] |
| Theory / measurement | 수식, synthetic data, 측정, 그래프, slide | [ ] |

---

## 5. 지금 정해야 할 것

- [ ] 주제 확정 (SSD ISP)
- [ ] 역할과 담당자
- [ ] 발표자 (1–2명)
- [ ] TA 답변: signal processing 주제로 인정되는지
- [x] 팀 번호: 16
