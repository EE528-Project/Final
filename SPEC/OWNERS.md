# OWNERS

> `PLAN/1110-task-assignment.xlsx`에서 담당이 정해지면 이 표를 채운다. **표에 이름이 없는 파일은 아무도 혼자 고치지 않는다.**

| 경로 | Part | Owner |
|---|---|---|
| `SPEC/` (interfaces 포함) | 공통 | **HJJ + LJH 둘 다 합의** |
| `CLAUDE.md` | 공통 | HJJ + LJH |
| `host/isp/defs.py`, `gen_defs.py`, 생성 파일 (`isp_defs.vh`, `isp_defs.h`) | P1 | TBD |
| `host/isp/gen.py`, `golden.py`, `evalm.py`, `model.py`, `host/tests/test_golden.py`, `test_gen.py` | P1 | TBD |
| `RTL_DIR/isp/flash_emu*.v`, `hw/tb/isp/tb_flash_emu.v` | P2 | TBD |
| `RTL_DIR/isp/isp_accel*.v`, `hw/tb/isp/tb_isp_accel.v` | P3 | TBD |
| `hw/` (P03 copy), `RTL_DIR/DMAController.v`, `RTL_DIR/riscv_core/RVCORE_TOP_AHB.v`, `RTL_DIR/FPGA_TOP.v`, `hw/tb/isp/tb_dmac_isp.v`, `tb_soc_isp.v`, `fw/lib/` — **단, 아래는 제외:** `RTL_DIR/isp/flash_emu*.v` (P2), `RTL_DIR/isp/isp_accel*.v` (P3), `RTL_DIR/isp/isp_defs.vh`와 `fw/lib/isp_defs.h` (P1 생성), `hw/tb/isp/tb_flash_emu.v` (P2), `hw/tb/isp/tb_isp_accel.v` (P3) | P4 | TBD |
| `fw/baseline_sw/`, `fw/isp_fw/` (`test_host/` 포함) | P5 | TBD |
| `host/isp/proto.py`, `run.py`, `plots.py`, `host/baseline/`, `host/tests/test_proto.py`, `results/` | P6 | TBD |
