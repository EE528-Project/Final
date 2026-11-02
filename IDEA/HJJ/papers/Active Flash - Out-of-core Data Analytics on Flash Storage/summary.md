# Active Flash: Out-of-core Data Analytics on Flash Storage

> **한 줄 요약:** SSD controller는 host보다 약 7배 느리지만, signal detection 같은 분석은 output이 90% 이상 줄어서 SSD 안에서 돌릴 만하다.
>
> **우리에게:** **가장 가까운 prior work.** threshold 기반 signal detection을 SSD 안에서 돌린 선례다. 우리 차별점을 말할 때 반드시 비교해야 한다. theory 담당 추천.

- S. Boboila, Y. Kim, S. S. Vazhkudai, P. Desnoyers, G. M. Shipman, IEEE MSST 2012
- PDF: `2012_MSST_ActiveFlash.pdf` (12쪽)

## 핵심 근거

- p.7 Fig. 4, Table III: controller(ARM Cortex-A9 1 GHz, Pandaboard로 대체)가 host(Core 2 Quad)보다 평균 7.2배 느리다. heartbeat detection은 controller에서 약 6.3 MB/s.
- detection 계열 application은 데이터를 90% 이상 줄였다.

## 읽을 곳 (약 35분)

| 순서 | 위치 | 시간 | 얻을 것 |
|---|---|---|---|
| 1 | p.5–6 §IV-A, Fig. 3 | 10분 | **heartbeat detection(SQRS: 10-tap convolution filter + threshold), peak detection, edge detection.** 모두 threshold 기반 detection. 우리 kernel과 비교할 대상 |
| 2 | p.7 §IV-C, Fig. 4, Table III | 10분 | controller throughput과 data reduction 측정값. 우리 R_D 가정값(SW 1 MB/s)과 비교 |
| 3 | p.3–4 §III-A, Table I | 10분 | host/controller 작업 분할 비율 f와 slowdown s의 model. 우리 model과 변수 비교 |
| 4 | p.2 §II-A | 5분 | SSD 내부 구조(channel, chip latency) 간단 정리 |

- **건너뛸 곳:** §III-B energy model, §V scheduling simulation (p.7–10)

## 우리와 겹치는가

| | Active Flash (MSST 2012) | 우리 |
|---|---|---|
| SSD 안에서 signal detection | 했다 | 한다 → **새롭다고 말할 수 없음** |
| threshold | 하나로 고정 | τ를 바꿔가며 sweep |
| 측정한 것 | throughput, slowdown, energy, data reduction(한 값) | throughput + **accuracy(P_D, P_FA)** |
| α와 threshold의 관계 | 다루지 않음 | 수식으로 유도 |
| 실행 | ARM software | HW accelerator + software 비교 |

**인용 문장:** "threshold 기반 signal detection을 SSD 안에서 실행한 선례가 있다(Boboila 2012). 다만 threshold는 하나로 고정되어 있었다."

## 수업 연결

- embedded CPU에서 분석 코드 실행 (L04)
- 이 논문이 software로 하던 filter를 우리는 HW accelerator로 옮긴다 (D08)
