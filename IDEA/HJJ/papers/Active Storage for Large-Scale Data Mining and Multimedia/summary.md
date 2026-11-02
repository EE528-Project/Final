# Active Storage for Large-Scale Data Mining and Multimedia

> **한 줄 요약:** disk 안의 느린 processor라도 filter로 data movement를 줄이면 server를 이기고, disk 수에 비례해 scale한다.
>
> **우리에게:** 우리 performance model의 출발점. "model로 예측하고 측정으로 확인한다"의 원조. **필수**

- E. Riedel, G. A. Gibson, C. Faloutsos, VLDB 1998, pp. 62–73
- PDF: `1998_VLDB_ActiveStorage.pdf` (scan본, 12쪽. PDF p.N = 인쇄 page 61+N)
- 아래 page는 모두 PDF viewer 기준

## 핵심 근거

- PDF p.8 Fig. 4a: Active Disk 10대는 58 MB/s까지 linear하게 늘었고, server는 26 MB/s에서 saturation됐다.
- PDF p.9 Fig. 7: model 예측과 측정이 15% 이내로 맞았다.

## 읽을 곳 (약 55분)

| 순서 | 위치 | 시간 | 얻을 것 |
|---|---|---|---|
| 1 | PDF p.4–5, §3, §3.1–3.2, Fig. 2 | 25분 | **performance model 식, 변수, crossover point, speedup 식.** 가장 중요 |
| 2 | PDF p.9, §5.4, Table 2, Fig. 7 | 15분 | parameter를 측정으로 구하는 법, 예측 vs 측정 그래프 그리는 법, 오차 원인 |
| 3 | PDF p.7–8, §4.3 edge detection | 10분 | threshold가 output 크기를 정한 사례 (256 KB → 9 KB) |
| 4 | PDF p.10, §6 | 5분 | 이득의 두 원천: parallelism과 filtering |

- **건너뛸 곳:** Table 1 hardware 표, §4.1–4.2 application 세부, §6 후반, §7

## 우리 프로젝트에 가져올 것

- 이 논문의 model은 단계가 겹쳐 도는 **pipelined model**(max)이다. 우리 sequential model(합)과 둘 다 예측해 비교한다.
- 변수 대응:

| Riedel | 우리 |
|---|---|
| N_in | S (data 크기) |
| N_out / N_in | α (output ratio) |
| r_n (interconnect rate) | B_L (UART bandwidth) |
| s_cpu / w | R_H (host throughput) |
| s'_cpu / w | R_D (device throughput) |

- link가 bottleneck이면 Riedel의 speedup도 R_D/B_L이 된다. 우리 상한과 같다.
- Riedel은 byte당 cycle 수 w를 **측정해서** model에 넣었다. 우리도 R_D를 cycle counter로 재서 넣는다.
- edge detection에서 threshold가 output 크기를 정했지만, threshold를 바꿔보지 않았고 accuracy와 묶지도 않았다. **우리 contribution이 들어갈 빈자리다.**

## 수업 연결

- 병목이 interconnect bandwidth다 → 우리는 UART link
- disk 안의 processor → 우리 RISC-V firmware (L04)
- model의 overlap 가정 → DMA로 구현 (D09)
