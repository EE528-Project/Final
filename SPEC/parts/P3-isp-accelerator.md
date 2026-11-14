# P3. ISP Accelerator (RTL)

**Owner:** HJJ  **Block:** B2  **Interfaces:** I2 (CSR), I5 (stream 입력)

## 목표

DMAC에서 오는 sample stream (2 sample / clock)을 받아 `02-algorithm.md`의 filter, page 통계, threshold 비교, event merge, FIFO를 **bit-exact**로 구현한다. τ 계산은 하지 않는다 (Firmware가 한다).

## 소유 파일

```
 RTL_DIR/isp/isp_accel.v          top (sub-modules: RTL_DIR/isp/isp_accel_*.v)
 hw/tb/isp/tb_isp_accel.v
```

## Module 경계

```
 module isp_accel (
   input  wire        clk, rst,
   // AHB slave (I2)
   input  wire        HSEL, HREADY, HWRITE,
   input  wire [31:0] HADDR, HWDATA,
   input  wire [1:0]  HTRANS,
   input  wire [2:0]  HSIZE,
   output wire        HREADYOUT, HRESP,
   output wire [31:0] HRDATA,
   // stream (I5)
   input  wire        s_en,
   input  wire [3:0]  s_wea,
   input  wire [15:0] s_addr,
   input  wire [31:0] s_din,
   output wire [31:0] s_dout
 );
```

- AHB 쪽은 `01-conventions.md` 5절 (새 AHB slave 공통 규칙)을 따른다. P03 `AHB_slave_wrapper`는 쓰지 않는다
- I5 word는 띄엄띄엄 올 수 있다 (flash `rdy` 멈춤)

## 내부 구조 (권장, 강제 아님)

```
 s_din --> [unpack 2 samples] --> [FIR lane A]--+--> [|y| sum] --> SUM
                                  [FIR lane B]--+
                                                +--> [compare y > TAU]
                                                       --> [merge: open/pos/peak]
                                                       --> [event FIFO 64] --> CSR
 committed state:  hist[15], open, pos, peak, NSAMP
 working state:    copy at ARM, written back at DETECT done
```

- 한 clock에 2 sample → merge 논리는 같은 clock 안에서 두 sample을 **순서대로** (작은 n 먼저) 처리해야 한다. 한 clock에 event가 최대 1개 닫힌다 (닫힘 → 다시 열림은 sample 2개가 필요하므로 같은 clock에 닫힘 + 열림 가능, 닫힘 2개는 불가)
- DSP 사용 예상: 2 lane × 16 tap = 32 multiplier (Arty-A7 100T: 240 DSP)

## Task

| ID | 내용 | MS | 의존 |
|---|---|---|---|
| T3.1 | FIR 2 lane, filter 상태, bit-exact y | MS3 | T1.1 |
| T3.2 | SUM 누적 + pass 제어 (ARM_STATS / ARM_DETECT, commit, DONE) | MS3 | T3.1 |
| T3.3 | 비교, merge, FIFO, DROP, FLUSH, POP | MS3 | T3.2 |
| T3.4 | CSR AHB slave (I2 register map) | MS3 | T3.2 |
| T3.5 | `tb_isp_accel` | MS3 | T3.3, T3.4, T1.3 |
| T3.6 | ROBUST (V9, I2 `BSUM`, `LSUM`, `LOC_*`): block 합, 후보별 잔차 합, LOC table, d = y − L로 비교. `tb_isp_accel` MODE 2. **Q13: LJH가 구현, HJJ가 review** | MS3 | T3.5, T1.8 |

## Done when (`tb_isp_accel` 통과)

- testbench는 CSR을 I2 4절 순서대로 쓰고, I5로 `samples.memh`의 page를 1 word / clock으로 넣는다 (DMAC 없이)
- STAT, NONSTAT × (ADAPTIVE k = 2.0 / 4.0 / 5.0, FIXED) × npages = 64에서:
  - page별 `SUM`이 `_pages.csv`의 sum과 같다
  - testbench가 `tau_from_sum`과 같은 식으로 τ를 계산해 쓴다
  - FIFO에서 꺼낸 (page, pos, peak)가 expected csv와 **완전히 같다**, `DROP`이 같다
- 같은 test를 **word 사이에 무작위 빈 clock을 넣어** 반복해도 결과가 같다
- 마지막 word 뒤 32 cycle 안에 DONE
- BUSY 중 TAU / COEF 쓰기와 POP이 무시됨, EVCNT ≠ 0일 때 ARM_DETECT / FLUSH가 무시됨, CTRL에 bit 2개를 쓰면 아무 일도 없음
- `CTRL = POP` 직후의 `lw EVCNT`가 줄어든 값을 읽음 (`01-conventions` 5절)
- ROBUST (T3.6): STAT, NONSTAT × ROBUST k = 2.0 / 4.0 / 5.0 × npages = 64 (gap 있음 / 없음)와 K = 1 (drop)에서 page별 `BSUM` = `_blocks.csv`, `LSUM` = s0 … s4, testbench가 3.5 규칙으로 계산한 c* = cand, event와 `DROP`이 expected와 같다. `LOC_*` 쓰기가 BUSY 중 무시되고, `LOC_SEL`은 0..4만 받고, RESET이 `LOC_IDX`, `LOC_SEL`, `BSUM`, `LSUM`을 0으로 만든다. FIXED / ADAPTIVE 결과와 DONE latency는 그대로
