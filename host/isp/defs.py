"""Single source of shared constants (SPEC/01-conventions.md 4, I1, I2, I3).

Do not hand-edit the generated files. Change a value here, then run
`python -m isp.gen_defs` to regenerate isp_defs.vh and isp_defs.h.

Every constant is listed once in GROUPS as (name, value, comment). The
names become module attributes (defs.PAGE_WORDS), `ISP_<name>` macros in
C and `ISP_<name>` defines in Verilog.
"""

from pathlib import Path

# Kind tag decides how the value is printed: 'dec' or 'hex' (32-bit address/mask).
GROUPS = [
    ("Data (01-conventions 4.1)", [
        ("CPU_HZ",             50_000_000, "dec", "CPU clock"),
        ("UART_BAUD_DEFAULT",  115200,     "dec", "default baud, 8N1"),
        ("NTAPS",              16,         "dec", "filter length"),
        ("SAMPLES_PER_WORD",   2,          "dec", "int16 samples per 32-bit word"),
        ("PAGE_BYTES",         4096,       "dec", "page size"),
        ("PAGE_WORDS",         1024,       "dec", "words per page"),
        ("PAGE_SAMPLES",       2048,       "dec", "samples per page"),
        ("PAGE_SAMPLES_LOG2",  11,         "dec", "mean = SUM >> 11"),
        ("FLASH_BYTES",        262144,     "dec", "256 KB"),
        ("FLASH_PAGES",        64,         "dec", "pages in flash"),
        ("FLASH_WORD_AW",      16,         "dec", "flash word address width (64K words)"),
        ("TR_CYCLES",          2500,       "dec", "page open latency (50 us @ 50 MHz)"),
        ("FIFO_DEPTH",         64,         "dec", "accelerator event FIFO"),
        ("PAGE_BUFFER",        1,          "dec", "1: accelerator keeps the last DMA-fed page; later passes replay it (one flash read per page, v3)"),
        ("PAGE_SCOPED_EVENTS", 1,          "dec", "1: an open event is closed at every page end (v3); 0: carried to the next page (v2.1)"),
        ("K_FRAC_BITS",        8,          "dec", "K is Q8.8"),
        ("RM_FRAC_BITS",       16,         "dec", "RUNNING: baseline and scale state in Q.16 (02-algorithm 3.6, v3)"),
        ("RM_SHIFT_MAX",       15,         "dec", "RUNNING: largest time-constant shift (sb, ss)"),
        ("RM_TAU_SS_LSB",      8,          "dec", "RUNNING: DETECT tau field = sb | ss << RM_TAU_SS_LSB (I1 3)"),
        ("RM_TAU_SA_LSB",      4,          "dec", "RUNNING: STA/LTA short time-constant shift sa in tau field bits [7:4] (02-algorithm 3.7, v4)"),
        ("RM_TAU_L_LSB",       12,         "dec", "RUNNING: lookback L in tau field bits [15:12] (02-algorithm 3.6.1, v3)"),
        ("RM_L_MAX",           15,         "dec", "RUNNING: largest lookback L (pages)"),
        ("RM_SLOTS",           3,          "dec", "RUNNING: state slots for the staggered lookback (02-algorithm 3.6.2, v3)"),
        ("RM_TAU_ST_LSB",      20,         "dec", "RUNNING: programmable stagger st in tau field bits [23:20] (02-algorithm 3.6.4, v4; 0, 1 = off; needs the history flag)"),
        ("RM_TAU_REV",         0x10000,    "hex", "RUNNING: tau field bit16 = backward-pass start (02-algorithm 3.6.3, v3; L = 0)"),
        ("EVENT_BYTES",        8,          "dec", "event record (pos u32, peak i32)"),
        ("FILTER_DELAY",       15,         "dec", "pulse start -> filter peak (NTAPS - 1)"),
        ("MATCH_TOL",          8,          "dec", "position tolerance in evaluation"),
    ]),
    ("ROBUST mode, V9 (02-algorithm 3.5)", [
        ("V9_BLK_LOG2",        7,          "dec", "128-sample blocks"),
        ("V9_NBLK",            16,         "dec", "blocks per page"),
        ("V9_NCAND",           5,          "dec", "location candidates c = 0..4"),
        ("V9_NTAB",            64,         "dec", "LOC table entries, c = 1..4 (c = 0 is 0)"),
    ]),
    ("Address map (01-conventions 4.2)", [
        ("ADDR_MEM",           0x1000_0000, "hex", "main memory (M1), 64 KB"),
        ("ADDR_FLASH",         0x2000_0000, "hex", "flash emulator (M9), 256 KB"),
        ("ADDR_UART",          0x8000_0000, "hex", "UART (M5)"),
        ("ADDR_CNT",           0x8000_0010, "hex", "cycle counter (M4)"),
        ("ADDR_SORTER",        0x8000_0100, "hex", "bitonic sorter (M6)"),
        ("ADDR_DMA",           0x8000_0200, "hex", "DMA CSR (M7)"),
        ("ADDR_ACCEL",         0x8000_0300, "hex", "ISP accelerator CSR (M2)"),
        ("WIDTH_M2",           8,           "dec", "accel CSR address width"),
        ("WIDTH_M9",           18,          "dec", "flash address width"),
        ("CNT_READ",           0x0,         "hex", "counter offset: read"),
        ("CNT_RESET",          0x4,         "hex", "counter offset: reset"),
        ("SORTER_DMA_DST",     0x8000_0108, "hex", "DMA DST for the sorter (I3)"),
    ]),
    ("I1 UART protocol", [
        ("SYNC_REQ",           0xA5, "hex", "host -> device SYNC"),
        ("SYNC_RSP",           0x5A, "hex", "device -> host SYNC"),
        ("HDR_BYTES",          4,    "dec", "SYNC, OP/TYPE, LEN u16"),
        ("LEN_MAX",            4100, "dec", "max payload length"),
        ("PROTO_VERSION",      0x0001_0000, "hex", "PING ACK payload"),
        ("OP_PING",            0x01, "hex", ""),
        ("OP_WRITE",           0x10, "hex", "u32 offset, data"),
        ("OP_READ",            0x11, "hex", "u32 offset, u32 nbytes"),
        ("OP_SETCOEF",         0x20, "hex", "int16 h[16]"),
        ("OP_DETECT",          0x30, "hex", "12-byte payload"),
        ("TYPE_ACK",           0x01, "hex", ""),
        ("TYPE_DATA",          0x11, "hex", ""),
        ("TYPE_RAW",           0x21, "hex", "u16 page, u16 0, data[4096]"),
        ("TYPE_EVENTS",        0x22, "hex", "u16 page, u16 n, record[n]"),
        ("TYPE_END",           0x2F, "hex", "20-byte payload"),
        ("TYPE_ERR",           0x7F, "hex", "u8 code, u8 op"),
        ("ERR_BAD_OP",         0x01, "hex", ""),
        ("ERR_BAD_LEN",        0x02, "hex", ""),
        ("ERR_BAD_RANGE",      0x03, "hex", ""),
        ("ERR_BAD_PARAM",      0x04, "hex", ""),
        ("ERR_HW_TIMEOUT",     0x05, "hex", ""),
        ("EXEC_HOST",          0, "dec", ""),
        ("EXEC_SW_ISP",        1, "dec", ""),
        ("EXEC_HW_ISP",        2, "dec", ""),
        ("MODE_FIXED",         0, "dec", ""),
        ("MODE_ADAPTIVE",      1, "dec", ""),
        ("MODE_ROBUST",        2, "dec", "V9 (02-algorithm 3.5)"),
        ("MODE_RUNNING",       3, "dec", "v3 page-restarted running mean (02-algorithm 3.6); DETECT tau field = sb | ss << 8"),
        ("DETECT_PAYLOAD_BYTES", 12, "dec", ""),
        ("DETECT_FLAG_HISTORY", 0x80, "hex", "mode byte bit 7: start the filter from the 15 samples before start_page (exact one-page answers, v3)"),
        ("END_PAYLOAD_BYTES",  20, "dec", ""),
        ("RW_MAX_BYTES",       4096, "dec", "max WRITE data / READ nbytes"),
        ("SETCOEF_BYTES",      32, "dec", ""),
        ("END_FLAG_DROP",      0x1, "hex", "END.flags bit0"),
        ("HW_TIMEOUT_CYCLES",  1_000_000, "dec", "accel / DMAC wait limit"),
    ]),
    ("I2 accelerator CSR offsets and bits", [
        ("ACCEL_CTRL",         0x00, "hex", "W: command"),
        ("ACCEL_STATUS",       0x04, "hex", "R: BUSY, DONE, DROPPED, OPEN"),
        ("ACCEL_TAU",          0x08, "hex", "R/W: int32 threshold"),
        ("ACCEL_SUM",          0x0C, "hex", "R: SUM of last finished pass"),
        ("ACCEL_EVCNT",        0x10, "hex", "R: events in FIFO"),
        ("ACCEL_EV_POS",       0x14, "hex", "R: FIFO head pos"),
        ("ACCEL_EV_PEAK",      0x18, "hex", "R: FIFO head peak"),
        ("ACCEL_DROP",         0x1C, "hex", "R: dropped since RESET"),
        ("ACCEL_NSAMP",        0x20, "hex", "R: committed sample count"),
        ("ACCEL_RM_CTL",       0x24, "hex", "R/W: RUNNING control: bit0 EN, bits[7:4] sb, bits[11:8] ss (RESET 0, v3)"),
        ("ACCEL_RM_K",         0x28, "hex", "R/W: RUNNING K, Q8.8 (RESET 0, v3)"),
        ("ACCEL_RM_B0",        0x2C, "hex", "R/W: RUNNING baseline state at ARM, int32 Q.16 (RESET 0, v3)"),
        ("ACCEL_RM_S0",        0x30, "hex", "R/W: RUNNING scale state at ARM, uint32 Q.16 (RESET 0, v3)"),
        ("ACCEL_RM_EN",        0x1,  "hex", "RM_CTL bit0"),
        ("ACCEL_RM_KEEP",      0x2,  "hex", "RM_CTL bit1: ARM keeps Bm, Sd (lookback, 02-algorithm 3.6.1, v3)"),
        ("ACCEL_RM_LOAD_LSB",  12,   "dec", "RM_CTL slot loaded at a DETECT ARM when MULTI (2 bits, 3.6.2)"),
        ("ACCEL_RM_OUT_LSB",   14,   "dec", "RM_CTL slot that drives d[n], tau[n] when MULTI (2 bits, 3.6.2)"),
        ("ACCEL_RM_MULTI",     0x10000, "hex", "RM_CTL bit16: staggered lookback, RM_SLOTS state slots (3.6.2)"),
        ("ACCEL_RM_REV",       0x20000, "hex", "RM_CTL bit17: REPLAY_DETECT runs the page buffer backward (3.6.3)"),
        ("ACCEL_RM_SA_LSB",    18,   "dec", "RM_CTL sa field LSB (4 bits): recursive STA/LTA when non-zero (3.7, v4)"),
        ("ACCEL_RM_SB_LSB",    4,    "dec", "RM_CTL sb field LSB (4 bits)"),
        ("ACCEL_RM_SS_LSB",    8,    "dec", "RM_CTL ss field LSB (4 bits)"),
        ("ACCEL_COEF0",        0x40, "hex", "R/W: COEF[i] at 0x40 + 4i"),
        ("ACCEL_BSUM0",        0x80, "hex", "R: BSUM[b] at 0x80 + 4b, b = 0..15"),
        ("ACCEL_LSUM0",        0xC0, "hex", "R: LSUM[c] at 0xC0 + 4c, c = 0..4"),
        ("ACCEL_LOC_IDX",      0xD4, "hex", "R/W: LOC table index 16*(c-1) + b"),
        ("ACCEL_LOC_DATA",     0xD8, "hex", "W: L_c[b] at LOC_IDX, then LOC_IDX + 1"),
        ("ACCEL_LOC_SEL",      0xDC, "hex", "R/W: candidate used by DETECT (RESET 0)"),
        ("ACCEL_HIST0",        0xE0, "hex", "R/W: filter history word i at 0xE0 + 4i = {hist[2i+1], hist[2i]}, hist[0] = latest sample (RESET 0, v3)"),
        ("ACCEL_HIST_WORDS",   8,    "dec", "history words (15 samples, 2 per word)"),
        ("ACCEL_CTRL_RESET",      0x01, "hex", "CTRL bit0"),
        ("ACCEL_CTRL_ARM_STATS",  0x02, "hex", "CTRL bit1"),
        ("ACCEL_CTRL_ARM_DETECT", 0x04, "hex", "CTRL bit2"),
        ("ACCEL_CTRL_FLUSH",      0x08, "hex", "CTRL bit3"),
        ("ACCEL_CTRL_POP",        0x10, "hex", "CTRL bit4"),
        ("ACCEL_CTRL_REPLAY_STATS",  0x20, "hex", "CTRL bit5: ARM_STATS fed from the page buffer (v3)"),
        ("ACCEL_CTRL_REPLAY_DETECT", 0x40, "hex", "CTRL bit6: ARM_DETECT fed from the page buffer (v3)"),
        ("ACCEL_ST_BUSY",      0x1, "hex", "STATUS bit0"),
        ("ACCEL_ST_DONE",      0x2, "hex", "STATUS bit1"),
        ("ACCEL_ST_DROPPED",   0x4, "hex", "STATUS bit2"),
        ("ACCEL_ST_OPEN",      0x8, "hex", "STATUS bit3"),
        ("ACCEL_DONE_LATENCY", 32,  "dec", "max cycles from last word to DONE"),
    ]),
    ("I3 DMAC CSR offsets and bits", [
        ("DMA_REG0",           0x00, "hex", "W: EN, DIR, PSEL / R: BUSY, DIR, PSEL"),
        ("DMA_LEN",            0x04, "hex", "words to move"),
        ("DMA_SRC",            0x08, "hex", "memory-side byte address"),
        ("DMA_DST",            0x0C, "hex", "peripheral-side byte address"),
        ("DMA_FLASH_CTRL",     0x10, "hex", "bit0 CLOSE_PAGES"),
        ("DMA_EN",             0x1, "hex", "REG0 bit0 (write)"),
        ("DMA_BUSY",           0x1, "hex", "REG0 bit0 (read)"),
        ("DMA_DIR",            0x2, "hex", "REG0 bit1"),
        ("DMA_PSEL",           0x4, "hex", "REG0 bit2: 1 = IO_PORT1 (accel)"),
        ("DMA_CLOSE_PAGES",    0x1, "hex", "FLASH_CTRL bit0"),
    ]),
]

ALL = [(n, v, k, c) for _, items in GROUPS for (n, v, k, c) in items]

_names = [n for n, _, _, _ in ALL]
assert len(_names) == len(set(_names)), "duplicate constant name"
globals().update({n: v for n, v, _, _ in ALL})

# derived values written as numbers above: keep them consistent
assert V9_NBLK == PAGE_SAMPLES >> V9_BLK_LOG2                     # noqa: F821
assert V9_NTAB == (V9_NCAND - 1) * V9_NBLK                       # noqa: F821
assert ACCEL_LSUM0 >= ACCEL_BSUM0 + 4 * V9_NBLK                  # noqa: F821
assert ACCEL_LOC_IDX >= ACCEL_LSUM0 + 4 * V9_NCAND               # noqa: F821
assert ACCEL_LOC_SEL < (1 << WIDTH_M2)                           # noqa: F821
assert ACCEL_HIST0 > ACCEL_LOC_SEL and ACCEL_HIST0 + 4 * ACCEL_HIST_WORDS <= (1 << WIDTH_M2)   # noqa: F821
assert 2 * ACCEL_HIST_WORDS >= NTAPS - 1                         # noqa: F821
assert ACCEL_NSAMP < ACCEL_RM_CTL < ACCEL_RM_K < ACCEL_RM_B0 < ACCEL_RM_S0 < ACCEL_COEF0   # noqa: F821
assert RM_SHIFT_MAX < (1 << (ACCEL_RM_SS_LSB - ACCEL_RM_SB_LSB)) and RM_FRAC_BITS > PAGE_SAMPLES_LOG2   # noqa: F821
assert ACCEL_RM_KEEP < (1 << ACCEL_RM_SB_LSB) and RM_TAU_L_LSB >= RM_TAU_SS_LSB + 4 and RM_L_MAX < 16   # noqa: F821
assert ACCEL_RM_LOAD_LSB >= ACCEL_RM_SS_LSB + 4 and ACCEL_RM_OUT_LSB == ACCEL_RM_LOAD_LSB + 2 and RM_SLOTS <= 4  # noqa: F821
assert ACCEL_RM_MULTI == 1 << (ACCEL_RM_OUT_LSB + 2) and ACCEL_RM_REV == ACCEL_RM_MULTI << 1                 # noqa: F821
assert RM_TAU_SA_LSB + 4 == RM_TAU_SS_LSB and ACCEL_RM_SA_LSB == (ACCEL_RM_REV.bit_length())   # noqa: F821
assert RM_TAU_REV == 1 << (RM_TAU_L_LSB + 4) and RM_TAU_ST_LSB > RM_TAU_REV.bit_length()                                                                 # noqa: F821

ROOT = Path(__file__).resolve().parents[2]
RTL_DIR = ROOT / "hw/EPIC_RV_FPGA/EPIC_RV_FPGA.srcs/sources_1/imports/src"
VH_PATH = RTL_DIR / "isp/isp_defs.vh"
H_PATH = ROOT / "fw/lib/isp_defs.h"
VECTORS = ROOT / "vectors"
RESULTS = ROOT / "results"
