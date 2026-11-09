# I6. Flash Emulator AHB Port (Firmware ↔ Flash)

| 항목 | 값 |
|---|---|
| 사이 | P5 Firmware (core, AHB) ↔ P2 Flash Emulator (AHB slave, P4가 M9에 연결) |
| base | `ADDR_FLASH = 0x2000_0000`, 크기 256 KB (`WIDTH_M9 = 18`) |
| offset | `HADDR[17:0]` |

## 1. 동작

| 항목 | 정의 |
|---|---|
| 쓰기 | byte / halfword / word (`HSIZE`, P03 `AHB_slave_wrapper`의 WBE 규칙과 같음). wait 없음. 열린 page를 바꾸지 않는다 |
| 읽기 | word. page 번호 = `HADDR[17:12]` |
| 열린 page | AHB port 전용 register `open_page_ahb` (DMA port와 **따로**). reset 후 "없음" |
| 같은 page 읽기 | wait 없음 (P03 SRAM과 같은 timing) |
| 새 page 읽기 | 그 읽기의 데이터 단계 첫 clock부터 **정확히 `TR_CYCLES` clock** 동안 `HREADYOUT = 0`, 그다음 clock에 `HREADYOUT = 1`과 data. 그 뒤 `open_page_ahb` = 그 page |
| 전송 판정 | `01-conventions.md` 5절: 읽기는 `HTRANS[1]`로 거르고, 쓰기는 HTRANS를 보지 않는다 |
| 쓰기 직후 읽기 | 쓰기가 반영된 값. 1 clock wait 허용 (`01-conventions.md` 5절) |
| page 닫기 | `close_pages` pulse (DMAC CSR `FLASH_CTRL`, I3)로 두 port 모두 "없음" |
| `HRESP` | 항상 OKAY (0) |

## 2. 공유

- AHB port와 DMA port는 같은 memory (true dual-port BRAM)를 본다
- 두 port가 같은 clock에 같은 word에 쓰는 경우는 정의하지 않는다 (Firmware가 만들지 않는다)
- 각 port는 자기 열린 page만 본다 (두 port의 latency는 서로 영향 없음)

## 3. 사용처

| 누가 | 무엇 |
|---|---|
| Firmware `WRITE` | Host data를 flash에 적재 |
| Firmware `READ` | 적재 확인 |
| HOST, SW_ISP mode | page를 word 단위로 읽음 (page마다 tR 한 번) |
| P03 sorter test | 정렬할 값을 flash에 쓰고 DMA로 sorter와 주고받음 |
