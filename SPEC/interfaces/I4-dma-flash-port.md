# I4. DMA Memory Port (DMAC ↔ Flash Emulator)

| 항목 | 값 |
|---|---|
| 사이 | P4 DMAC (requester) ↔ P2 Flash Emulator (responder) |
| 기반 | P03 DMEM port 1 규칙 (읽기 1 clock 뒤 data) + `rdy` 추가 |
| clock | `clk` (50 MHz), 단일 domain |

## 1. 신호 (Flash 쪽 이름)

| 신호 | 방향 (Flash 기준) | 폭 | 뜻 |
|---|---|---|---|
| `dma_en` | in | 1 | 이 clock에 요청이 있다 |
| `dma_wbe` | in | 4 | byte write enable. 0이면 읽기, 0이 아니면 쓰기 |
| `dma_addr` | in | 16 | **word** address (0 … 65535) |
| `dma_din` | in | 32 | 쓸 data |
| `dma_dout` | out | 32 | 읽은 data |
| `dma_rdy` | out | 1 | 이 clock의 요청을 받을 수 있다 (combinational) |

DMAC 쪽 P03 이름과의 대응: `O_DMEM_EN → dma_en`, `O_DMEM_WEA → dma_wbe`, `O_DMEM_ADDR → dma_addr`, `O_DMEM_DIN → dma_din`, `I_DMEM_DOUT ← dma_dout`, 새 입력 `I_DMEM_RDY ← dma_rdy`.

## 2. 규칙

| 항목 | 정의 |
|---|---|
| 받아들임 | clock c에서 `dma_en && dma_rdy`이면 그 요청을 받는다 |
| 읽기 data | clock c에 받은 읽기의 data는 clock c+1에 `dma_dout`에 나오고, 다음에 받은 읽기까지 유지 |
| 쓰기 | clock c에 받은 쓰기는 clock c의 끝에 memory에 반영. busy가 아니면 쓰기는 page와 무관하게 받는다 (`rdy = 1`, latency 없음, 열린 page를 바꾸지 않음) |
| page | page 번호 = `dma_addr[15:10]` (1024 word = 4 KB) |
| 열린 page | DMA port 전용 register `open_page_dma`. reset 후, 그리고 `close_pages` pulse 후 "없음" |
| `rdy` | 쓰기: `!busy`. 읽기: `!busy && (page(dma_addr) == open_page_dma)` |
| page 열기 | `dma_en && 읽기 && !busy && page != open_page_dma`인 clock (= 첫 요청 clock)에 그 요청은 받지 않고 tR를 시작한다 |
| tR 길이 | **첫 요청 clock을 포함해 정확히 `TR_CYCLES` clock 동안 `rdy = 0`.** 즉 `busy`는 첫 요청 다음 clock부터 `TR_CYCLES − 1` clock. 그다음 clock에 `open_page_dma = page`, 같은 요청이 받아들여진다 |
| busy 중 | `rdy = 0` (읽기, 쓰기 모두 받지 않음) |

```
 clk        _/‾\_/‾\_/‾\_ ... _/‾\_/‾\_/‾\_/‾\_
 dma_en     ‾‾‾‾‾‾‾‾‾‾‾‾‾ ... ‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾
 dma_addr   < A0 (new page)            >< A1 >< A2 >
 dma_rdy    ______________ ... ______/‾‾‾‾‾‾‾‾‾‾‾‾‾‾
 busy       ___/‾‾‾‾‾‾‾‾‾‾ ... ‾‾‾‾\______________
            <------ rdy low: exactly TR_CYCLES clocks ------>
            (first request clock included)
 dma_dout                                 < D0 >< D1 >
```

## 3. DMAC가 지킬 것

- 받아들여지지 않은 요청은 **같은 address로 계속 낸다** (index를 올리지 않는다)
- peripheral 쓰기는 읽기가 **받아들여진** clock의 다음 clock에 낸다 (P03의 "읽고 다음 clock에 쓰기"를 받아들임 기준으로)
- 받아들여진 읽기가 연속이면 1 word / clock (P03과 같은 처리량)
