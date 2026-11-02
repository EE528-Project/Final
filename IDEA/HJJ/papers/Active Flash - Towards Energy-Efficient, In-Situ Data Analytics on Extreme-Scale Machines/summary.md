# Active Flash: Towards Energy-Efficient, In-Situ Data Analytics on Extreme-Scale Machines

> **한 줄 요약:** simulation output을 SSD에서 바로 분석하면, 별도 analysis node보다 싸고 energy도 적게 쓴다.
>
> **우리에게:** 실제 SSD firmware(OpenSSD)에 ISP 기능을 넣은 prototype. 우리 UART command와 firmware 설계에 참고. 또 α를 상수로 두는 대표 사례라 우리 차별점을 말할 때 쓴다. SW/firmware 담당 추천.

- D. Tiwari, S. Boboila, S. S. Vazhkudai, Y. Kim, X. Ma, P. J. Desnoyers, Y. Solihin, USENIX FAST 2013, pp. 119–132
- PDF: `2013_FAST_ActiveFlash.pdf` (14쪽)

## 핵심 근거

- p.9–10 Fig. 3–4: cost와 energy 비교.
- p.11–12: Jasmine OpenSSD(Indilinx Barefoot ARM 87.5 MHz, SATA 2) 위의 실제 prototype.

## 읽을 곳 (약 30분)

| 순서 | 위치 | 시간 | 얻을 것 |
|---|---|---|---|
| 1 | p.10–12 §6, Fig. 5–6, Table 6–7 | 15분 | **실제 SSD firmware에 ISP를 넣은 방법.** reserved LBA로 command 전달, command format(operation + LBA extent 목록 + option), I/O 요청이 오면 분석을 멈추는 preemption |
| 2 | p.4–6 §3, 식 (10)–(11) | 10분 | "다음 output 전에 분석을 끝내야 한다"는 throughput 조건. α가 상수로 들어가는 위치 |
| 3 | p.7–8 Table 2, Table 4 | 5분 | parameter 값, kernel별 controller/host throughput |

- **건너뛸 곳:** staging ratio, interconnect, energy와 cost 식 (§3 대부분, §5 후반)

## 우리와 겹치는가

- α를 "data reduction factor"라는 **상수 parameter**로 둔다 (Table 2, 기본값 1 = 감소 없음). α가 무엇으로 정해지는지는 다루지 않는다.
- kernel은 mean, grep, transpose, PCA, gzip, fingerprint, k-means. signal detection이나 accuracy는 없다.
- **인용 문장:** "prior work는 α를 주어진 상수로 둔다. 우리는 α를 detection threshold에서 유도한다."

## 우리 프로젝트에 가져올 것

- command format: operation + 주소 범위 + option → 우리 `ISP_DETECT τ [hw|sw]`
- firmware event loop: I/O 요청과 분석 작업을 한 loop에서 처리하는 구조

## 수업 연결

- firmware command 처리, event loop (L04)
- flash → DRAM data movement (D09)
