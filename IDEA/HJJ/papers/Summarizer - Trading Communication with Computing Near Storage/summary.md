# Summarizer: Trading Communication with Computing Near Storage

> **한 줄 요약:** SSD의 약한 core에 일을 전부 넘기면 오히려 느리고, 넘길 비율을 동적으로 정해야 이득이 난다.
>
> **우리에게:** "communication vs computation" trade-off라는 같은 축의 연구. 우리 Figure 2(link bandwidth별 speedup)와 같은 실험 형식. theory 담당 추천.

- G. Koo, K. K. Matam, T. I, H. V. K. G. Narra, J. Li, H.-W. Tseng, S. Swanson, M. Annavaram, MICRO-50 2017, pp. 219–231, doi:10.1145/3123939.3124553
- PDF: `2017_MICRO_Summarizer.pdf` (13쪽)

## 핵심 근거

- p.9 Fig. 5, p.10: dynamic mode는 TPC-H에서 평균 15.7%, 최대 20% 빨라졌다.
- 전부 SSD에서 처리하면 크게 느려진다.

## 읽을 곳 (약 55분)

| 순서 | 위치 | 시간 | 얻을 것 |
|---|---|---|---|
| 1 | p.3–4 §2.2 | 10분 | 유일한 해석식("slack"): flash read 속도를 해치지 않는 byte당 instruction 예산 ≈ t·n·m/(b·p) |
| 2 | p.4–5 Fig. 2–3, Table 1 | 15분 | task queue, command 종류(READ_PROC/READ_FILT/FINAL), static/dynamic mode |
| 3 | p.8–10 §6, Fig. 5 | 15분 | offload 비율 sweep과 dynamic mode 결과 |
| 4 | p.10–11 Fig. 6–7 | 10분 | **internal/external bandwidth 비율 sweep.** 우리 Figure 2와 같은 실험 |
| 5 | p.11–12 related work | 5분 | 분야 지도 |

- **건너뛸 곳:** §4 application 상세, Fig. 8 가격 분석

## 우리와 겹치는가

- closed-form win condition이 없다. dynamic mode는 queue가 비었는지 보는 heuristic이다.
- similarity join에 threshold가 있지만 accuracy를 조절하는 knob으로 쓰지 않는다. **우리 contribution과 겹치지 않는다.**

## 우리 프로젝트에 가져올 것

- slack 식을 우리 변수로 바꾸면 "sample당 FIR cycle ≤ f_clk / flash bandwidth"가 된다. accelerator throughput 목표의 근거.
- ARM을 200 MHz로 일부러 느리게 돌려 실제 SSD를 흉내 냈다(p.8–9). "느린 device를 의도적으로 emulation"하는 우리 방법의 선례.

## 수업 연결

- firmware와 FTL (L04)
- NVMe queue와 doorbell = memory-mapped register(L04)와 DMA(D09) 개념. 우리는 UART command로 대체
