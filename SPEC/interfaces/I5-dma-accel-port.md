# I5. DMA Stream Port (DMAC IO_PORT1 → Accel)

| 항목 | 값 |
|---|---|
| 사이 | P4 DMAC (`IO_PORT1`) → P3 Accelerator |
| 방향 | DMAC → Accel만 (Accel에서 읽지 않는다) |

## 1. 신호 (Accel 쪽 이름)

| 신호 | 방향 (Accel 기준) | 폭 | 뜻 | DMAC 이름 |
|---|---|---|---|---|
| `s_en` | in | 1 | 접근 있음 | `O_IO_PORT1_EN` |
| `s_wea` | in | 4 | 0이 아니면 쓰기 | `O_IO_PORT1_WEA` |
| `s_addr` | in | 16 | **무시** | `O_IO_PORT1_ADDR` |
| `s_din` | in | 32 | sample 2개 | `O_IO_PORT1_DIN` |
| `s_dout` | out | 32 | 항상 0 | `I_IO_PORT1_DOUT` |

## 2. 규칙

- `s_en && s_wea != 0`인 clock마다 word 하나를 받는다. **Accel은 매 clock 받을 수 있어야 한다** (멈춤 신호 없음)
- **word 사이에 빈 clock이 생길 수 있다** (flash `rdy` = 0으로 DMAC가 멈출 때). Accel은 연속이든 띄엄띄엄이든 같은 결과를 내야 한다
- word 안 순서: `s_din[15:0]` = 앞 sample (작은 n), `s_din[31:16]` = 뒤 sample
- word 순서 = DMAC가 보내는 순서 = flash address 오름차순
- BUSY가 아닐 때 받은 word는 무시 (I2 3절)
