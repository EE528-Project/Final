# Query Processing on Smart SSDs: Opportunities and Challenges

> **한 줄 요약:** SSD internal bandwidth가 host link보다 넓어서, 결과가 적은 query는 약한 SSD CPU에서 처리하는 편이 빠르다.
>
> **우리에게:** 실제 SSD 구조도, 그리고 "output이 작으면 이기고 크면 진다"는 역전을 실제 SSD로 보인 근거. **필수**

- J. Do, Y.-S. Kee, J. M. Patel, C. Park, K. Park, D. J. DeWitt, SIGMOD 2013, pp. 1221–1230, doi:10.1145/2463676.2465295
- PDF: `2013_SIGMOD_SmartSSD.pdf` (10쪽)

## 핵심 근거

- p.5 Fig. 5(a): selectivity 0.1%에서 Smart SSD 약 78초, 일반 SSD 약 207초 (2.6배).
- selectivity 100%에서는 Smart SSD가 43% 느리다 (p.8). 우리 α에 따른 역전과 같은 현상.

## 읽을 곳 (약 45분)

| 순서 | 위치 | 시간 | 얻을 것 |
|---|---|---|---|
| 1 | p.2 Fig. 1–2, §2 (p.2–3) | 10분 | **실제 SSD 구조도**: host interface controller, embedded CPU, SRAM, DRAM, flash controller, channel. internal/external bandwidth 추세 |
| 2 | p.4 Table 1, p.5 하단 | 5분 | internal 1,560 MB/s vs external 550 MB/s. 이론값만큼 안 나오는 이유: 모든 channel이 DRAM을 공유해 DMA가 serialize됨 |
| 3 | p.5–6 Fig. 4–5, §4.2.1 | 15분 | selectivity와 page당 연산량에 따른 speedup과 역전 |
| 4 | p.7 상단 | 5분 | aggregate query는 output이 작아서 항상 이긴다. 우리 α model과 같은 관찰 |
| 5 | p.8 §4.3 후반 | 5분 | 약한 CPU(cache 없음), JTAG debugging 같은 실제 어려움 |
| 6 | p.3 §3 | 5분 | OPEN/GET/CLOSE session protocol. 우리 UART command 설계에 참고 |

- **건너뛸 곳:** TPC-H schema, Q6 세부, energy 수치, §5, DBMS 논의

## 우리 프로젝트에 가져올 것

- proposal의 "실제 SSD" 그림은 p.2 Fig. 1–2를 기준으로 그린다.
- "internal bandwidth가 이론만큼 안 나온다(DMA serialize)"는 관찰은 우리 R_D가 예상보다 낮게 나올 때 설명 근거가 된다.

## 수업 연결

- SRAM/DRAM 계층, 공유 DRAM으로 인한 bottleneck
- flash controller의 DMA (D09)
- 사용자 코드를 firmware에 넣는 방식 (L04)
