# P2. Flash Emulator (RTL)

**Owner:** HJJ  **Block:** B1  **Interfaces:** I4 (DMA port), I6 (AHB port)

## 목표

256 KB 저장 공간과 page 열기 latency (tR)를 흉내 내는 dual-port memory. AHB 쪽과 DMA 쪽 모두 같은 latency 규칙을 따른다.

## 소유 파일

```
 RTL_DIR/isp/flash_emu.v        (sub-modules allowed: RTL_DIR/isp/flash_emu_*.v)
 hw/tb/isp/tb_flash_emu.v
```

## Module 경계

```
 module flash_emu (
   input  wire        clk, rst,
   // AHB slave (I6)
   input  wire        HSEL, HREADY, HWRITE,
   input  wire [31:0] HADDR, HWDATA,
   input  wire [1:0]  HTRANS,
   input  wire [2:0]  HSIZE,
   output wire        HREADYOUT, HRESP,
   output wire [31:0] HRDATA,
   // DMA port (I4)
   input  wire        dma_en,
   input  wire [3:0]  dma_wbe,
   input  wire [15:0] dma_addr,
   input  wire [31:0] dma_din,
   output wire [31:0] dma_dout,
   output wire        dma_rdy,
   // control
   input  wire        close_pages      // 1-clock pulse: both ports -> no open page
 );
```

- parameter: `TR_CYCLES` (기본 `` `ISP_TR_CYCLES ``)
- AHB 쪽은 `01-conventions.md` 5절 (새 AHB slave 공통 규칙)을 따른다. P03 `AHB_slave_wrapper`는 쓰지 않는다
- 쓰기 데이터 단계와 읽기 주소 단계가 겹치면 BRAM AHB 쪽 port가 충돌하므로 1 clock wait를 넣어 처리한다
- input `close_pages`: 1 clock pulse가 오면 두 port의 열린 page를 모두 "없음"으로 (P4가 DMAC CSR에서 연결, I3)

## Task

| ID | 내용 | MS | 의존 |
|---|---|---|---|
| T2.1 | 256 KB true dual-port BRAM (Vivado가 BRAM으로 추론하는 코드) | MS3 | T1.1 |
| T2.2 | AHB port + page latency (I6) | MS3 | T2.1 |
| T2.3 | DMA port + `rdy` + page latency (I4) | MS3 | T2.1 |
| T2.4 | `tb_flash_emu` | MS3 | T2.2, T2.3 |

## Done when (`tb_flash_emu` 통과)

- `samples.memh`를 AHB로 쓰고 AHB와 DMA로 각각 다시 읽어 전부 일치
- 새 page 첫 읽기: AHB에서 `HREADYOUT = 0`이 정확히 `TR_CYCLES` clock, DMA에서 `dma_rdy = 0`이 정확히 `TR_CYCLES` clock (세는 기준: I4 2절, I6 1절)
- `close_pages` 뒤 같은 page를 다시 읽으면 다시 tR
- `sw` 직후 `lw` (같은 word, 다른 word 모두)가 쓴 뒤의 값을 돌려줌
- HTRANS = IDLE인 읽기 주소는 page를 열지 않음
- 같은 page 연속 읽기: DMA 1 word / clock, AHB wait 0
- 한 port가 page를 열어도 다른 port의 열린 page는 그대로
- byte / halfword 쓰기가 WBE대로 반영
- 합성 시 BRAM으로 추론됨 (P4가 T4.7에서 확인)
