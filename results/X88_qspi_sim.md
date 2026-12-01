# X88: QSPI flash read port (I9), RTL simulation (2026-12-01)

- design: `qspi_flash_port.v` (I4 responder, 0x6B quad output read, SCK = clk / 2, one-word sequential prefetch)
- bench: `hw/tb/isp/tb_qspi_flash.v`, behavioural QSPI NOR model (0x6B only, 256 KB random image), requests as the DMAC issues them (I4)
- result: 8 pages read back to back + 256 random-address reads = 8,448 words, 0 errors -> **PASS** (`results/X88_qspi_sim.log`)
- cycles for one 4 KB page read sequentially: **16,468** (prediction 16,464 +- 1 %: met) = 329 us at 50 MHz
- consequence: on the board flash (quad, 25 MHz SCK) the read path is flash-bound: page read 329 us > accelerator page time (parallel 137 us, folded 178 us), so folding costs no time there
- limits: the flash model and the controller were written by the same author from the same reading of the 0x6B command; the board check (E2 step 2: STARTUPE2 SCK, pins, real flash timing and dummy cycles) is not done (user: RTL / simulation only today)

Fixes made before the first PASS (logged in SPEC/CHANGELOG.md): RTL byte assembly (last nibble placed in bits 31:28), stall rule (SCK held one extra clock per word: 17,492 clocks), bench seed reuse ($random(k) overwrote the loop variable), bench check one word late (compared the word accepted at the edge with the previous word, against the I4 timing).
