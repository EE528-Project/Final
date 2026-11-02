# Biscuit: A Framework for Near-Data Processing of Big Data Workloads

> **한 줄 요약:** 약한 SSD CPU만으로는 부족하고, flash 옆에 HW filter가 있어야 ISP 이득이 크게 난다.
>
> **우리에게:** "왜 HW accelerator인가"의 근거, 그리고 accelerator를 어디에 두는지에 대한 구조 template. HW 담당 추천.

- B. Gu, A. S. Yoon, D.-H. Bae, et al. (Samsung), ISCA 2016, pp. 153–165, doi:10.1109/ISCA.2016.23
- PDF: `2016_ISCA_Biscuit.pdf` (13쪽. PDF p.1 = 인쇄 page 153)

## 핵심 근거

- p.10 Fig. 10: TPC-H에서 speedup이 I/O 감소량을 따라간다.
- 예: Q14는 I/O 315배 감소, speedup 166.8배. 상위 5개 query 평균 15.4배.

## 읽을 곳 (약 40분)

| 순서 | 위치 | 시간 | 얻을 것 |
|---|---|---|---|
| 1 | p.3 Fig. 2 | 5분 | **host ↔ SSD 구조와 channel별 HW pattern matcher 위치.** 우리 architecture 그림의 template |
| 2 | p.5 하단, p.6 Table I | 5분 | 실제 SSD spec: ARM Cortex-R7 2 core @750 MHz, cache coherence 없음, PCIe Gen3 x4 |
| 3 | p.8 Fig. 7 | 5분 | internal bandwidth > PCIe 한계. HW IP를 제어하는 SW overhead |
| 4 | p.9 Table V, Fig. 8 | 10분 | string search 5.3–8.3배, offload 여부를 정하는 heuristic |
| 5 | p.10 Fig. 10, p.11 "Is NDP for all?" | 10분 | 어떤 작업에서 이득인가, "embedded CPU로는 못 따라간다" |
| 6 | p.7 Table II | 3분 | 고정 communication overhead 수치 |

- **건너뛸 곳:** p.4–5 programming model code, p.6 runtime 세부, p.8 Table IV, RAID 논의

## 우리 프로젝트에 가져올 것

- detection accelerator를 flash emulator 바로 뒤 data path에 둔다 (Fig. 2의 pattern matcher 위치).
- HW IP를 register로 제어하는 SW overhead를 측정 항목에 포함한다.

## 수업 연결

- channel별 HW IP를 register로 제어 = sorter를 memory-mapped register로 제어하는 수업 구조 (D08, L04)
- DMA channel을 아껴 써야 할 resource로 다룬다 (D09)
- firmware: cooperative multithreading, bounded queue. 우리 command loop 설계에 참고
