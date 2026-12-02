# 기준 배치 (원격 field node)의 선행 근거 (ARGUMENT 21.1, P1)

> **정정 (12/2 18:35, A2 리뷰 · 원문 대조, ARGUMENT 27):** 검출기 설정의 몫은 같은 설정 replay 101/589 (약 17 %)로 인용한다 (1–5 %는 network 전체). "did not experiment"는 '바꿔 보지 않았다'이며 설정은 원격 command와 Deluge로 바꿀 수 있었다. 이 사례는 'trigger 후 가져오기' 구조의 근거이지 LoRa · 며칠 archive 배치의 근거가 아니다 (FreeWave · 802.15.4, D-cell 1주, 1 MB).

작성 12/2 17:18. PDF는 `tmp/me/paper/refs/deploy/`. 인용은 PDF 쪽 번호 (pdftotext 기준 쪽 = 논문 쪽 순서).

## 1. 화산 감시 sensor network (Werner-Allen et al., "Fidelity and Yield in a Volcano Monitoring Sensor Network", OSDI 2006)

`volcano_osdi06.pdf` (USENIX 공개 PDF, 16쪽)

| 우리 정의의 요소 | 원문 | 쪽 |
|---|---|---|
| raw를 radio로 못 보냄 | "Due to limited radio bandwidth (less than 100 Kbps when accounting for MAC overhead), it is infeasible to continuously transmit the full-resolution signal." | 2 |
| 여러 sensor를 node flash에 연속 저장, block마다 시각 | "each node continuously samples its seismic and acoustic sensors at 100 Hz, storing the data to flash memory. Data is stored as 256-byte blocks in the flash. Each block is tagged with the local timestamp corresponding to the first sample in the block." | 3 |
| battery node | "Nodes were powered by two D-cell batteries" | 3 |
| 1단 = 재귀 적응형 검출기 (두 EWMA의 비 = recursive STA/LTA) | "nodes run an event detection algorithm that computes two exponentially-weighted moving averages (EWMA) over the input signal with different gain settings. When the ratio between the two EWMAs exceeds a threshold, the node transmits an event report" | 3 |
| 저장된 raw를 base station이 block 단위로 가져옴 | "For each of the 206 blocks in the 60 sec window, the base sends a block request to the node. The node reads the requested block from flash and transmits the data" | 3 |
| **쓸 때 고정한 설정이 실패 → 질의 때 설정의 동기** | "the sensor network triggered on just 7 events, suggesting that our detection accuracy is very low (about 1%)" … "still only about 5%." … "In the end, we believe that our low detection rate is the result of the parameters used in the EWMA-based event detection algorithm. These parameters were chosen prior to the deployment … We did not experiment with modifying them in the field. … We plan to tune our event-detection parameters for future deployments" | 7 |
| 회수가 어려움 | "The long hike and lack of roads prevented frequent returns to the deployment site" | 3 |

**우리와의 차이 (원고에 쓸 문장의 뼈대):** 그들의 1 MB flash는 약 20분 circular buffer라 지난 data에 새 설정을 적용할 수 없었다. 지금의 1 Gbit SPI NAND는 몇 시간에서 며칠을 담는다 → 같은 node가 **저장된 raw에 새 EWMA 설정으로 다시 묻는** 것이 가능해진다. 그때 생기는 문제 (어느 block에서나 시작하는 재귀 상태, block 사이 질의 일관성, 읽기 수)가 우리 문제다.

## 2. 할 일

- Lance (Werner-Allen et al., SenSys 2008): OpenAlex상 closed access, 공식 공개 PDF 없음 (12/2 확인) → 원문 확인 전에는 인용하지 않는다
- LoRa: SF7 bit rate, EU868 1 % duty cycle 원문 (1201-energy-sources.md에 있는 출처 재확인)
- 구조물 감시 (예: Golden Gate Bridge, Kim et al. IPSN 2007)의 '저장 후 회수' 사례
