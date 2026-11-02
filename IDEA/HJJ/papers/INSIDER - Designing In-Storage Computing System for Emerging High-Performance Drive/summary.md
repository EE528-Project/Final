# INSIDER: Designing In-Storage Computing System for Emerging High-Performance Drive

> **한 줄 요약:** FPGA accelerator를 drive data path에 끼우면 interconnect bottleneck(data movement wall)을 넘는다.
>
> **우리에게:** FPGA로 ISP를 만든 가장 직접적인 선례. accelerator interface, DRAM으로 flash를 emulation하는 방법, pipelined model까지 그대로 참고한다. **필수**

- Z. Ruan, T. He, J. Cong, USENIX ATC 2019, p. 379부터
- PDF: `2019_ATC_INSIDER.pdf` (17쪽, p.1은 USENIX 표지)

## 핵심 근거

- p.11 Fig. 10: link가 좁을수록(PCIe x8) speedup의 주 원인이 data reduction이다. **우리 punchline의 직접 증거.**
- host만 쓸 때보다 7–11배, ARM 기반 ISP보다 평균 12배 (p.13 Fig. 12). 우리 SW ISP vs HW ISP 비교의 근거.

## 읽을 곳 (약 60분)

| 순서 | 위치 | 시간 | 얻을 것 |
|---|---|---|---|
| 1 | p.3–4 §2.1, Fig. 1–3 | 10분 | drive internal bandwidth가 PCIe를 추월한다는 동기 |
| 2 | p.5 Fig. 4, §3.2.1 | 15분 | **control plane과 data plane 분리, accelerator 위치** |
| 3 | p.8 Fig. 6, §3.5 | 15분 | **input/output/parameter FIFO 3개 interface, pipeline 식 t = max(t_read, t_comp, t_trans, t_host)** |
| 4 | p.9 Fig. 7–8 | 10분 | DRAM으로 flash emulation, delay/throttle unit. **우리 BRAM flash emulator의 직접 선례** |
| 5 | p.11 Fig. 10, Table 5 | 10분 | bottleneck이 어디인지(PCIe/drive/compute) 분석하는 법 |
| 6 | p.12 Table 6 | 3분 | Artix급 FPGA(XC7A200T) resource 사용량. 우리 resource 추정 참고 |

- **건너뛸 곳:** p.6–7 file system 세부, Fig. 11, Fig. 13

## 우리 프로젝트에 가져올 것

- detection accelerator를 "BRAM → DMA → filter → output FIFO" streaming 구조로 만든다.
- τ와 filter coefficient는 parameter interface(우리는 memory-mapped register)로 넘긴다.
- pipelined model(max)을 sequential model과 함께 예측한다.

## 수업 연결

- HLS로 만든 accelerator. 우리는 Verilog로 직접 만든다 (D08)
- DMA와 storage controller가 FPGA resource의 대부분을 차지한다 (D09)
- FIFO와 credit 기반 flow control = bus의 handshake, back-pressure와 같은 개념 (D03, D04, D07)
- control plane의 register (L04)
- resource 사용량, system-level simulator (L08)
