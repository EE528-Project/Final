# Cosmos+ OpenSSD: Rapid Prototype for Flash Storage Systems

> **한 줄 요약:** FPGA 하나 안에 SSD controller HW와 FTL firmware를 모두 공개한 연구용 SSD다.
>
> **우리에게:** 실제 SSD의 block 구조와 FTL을 공부하는 교재. 우리 "작은 SSD"의 큰 형님. SW/firmware 담당 추천.

- J. Kwak, S. Lee, K. Park, J. Jeong, Y. H. Song, ACM TOS 16(3), Art. 15, 2020, doi:10.1145/3385073
- PDF: `CosmosPlus_OpenSSD_TechDoc.pdf`
  - **논문이 아니라** 공식 GitHub의 2017 tutorial slide(167쪽)다. 논문 원문은 무료 PDF가 없다.

## 핵심 근거

- p.29: 전체 block diagram. Cortex-A9과 DDR3, NVMe controller(DMA 포함), NAND flash controller 8 channel이 AXI로 연결된다.
- p.16: spec. 8 channel × 8 way. control은 AXI-Lite 32b, data는 AXI 64b burst로 분리.

## 읽을 곳 (167쪽 중 약 30쪽, 약 60분)

| 순서 | 위치 | 시간 | 얻을 것 |
|---|---|---|---|
| 1 | p.4, p.29–30 | 10분 | **SSD 계층(host interface FW / FTL / driver / HW)과 SoC block diagram.** control bus와 data bus 분리 |
| 2 | p.18–21 | 10분 | flash channel/way 구조, page 크기, signal 공유 방식 |
| 3 | p.31–35 | 10분 | flash controller 내부: bus interface → BCH ECC → PHY. pipeline 구조 |
| 4 | p.36–38 | 5분 | NVMe host interface와 DMA engine |
| 5 | p.39–47 | 20분 | GreedyFTL: address mapping table, LPN → die interleaving, GC, command scheduler |
| 6 | p.164–165 | 5분 | channel bandwidth 계산 (약 173 MB/s) |

- **건너뛸 곳:** p.54–163 (board 설치, Vivado/SDK 사용법), p.5–9 (역사)

## 우리 구조와 대응

| Cosmos+ | 우리 |
|---|---|
| NVMe/PCIe host interface | UART |
| NAND flash controller + NAND | BRAM flash emulator (AHB slave) |
| BCH ECC (HW accelerator 자리) | **matched filter detection accelerator** |
| ARM + GreedyFTL | RISC-V + FTL-lite (p.42–43 mapping table을 단순화) |
| AXI-Lite control / AXI data | AHB + memory-mapped register / DMA |
| UART debug monitor (p.13) | UART |

## 수업 연결

- 이 platform 자체가 "FPGA 위의 application-specific SoC"다. 수업 전체(L04, D03–D09, L08)의 산업 버전.
