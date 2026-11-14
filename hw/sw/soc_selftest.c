/* ==========================================================================
 * soc_selftest.c  -  board bring-up test of the final SoC (no host script)
 *
 *   T1 cycle counter                       T6 DMA flash <-> sorter (P03 path)
 *   T2 flash AHB word / half / byte writes T7 accelerator CSR (I2) basics
 *   T3 flash tR on a new page (AHB, I6)    T8 HW_ISP == SW_ISP on synthetic data
 *   T4 FLASH_CTRL.CLOSE_PAGES (I3)            (ADAPTIVE and FIXED, 4 pages,
 *   T5 AHB / DMA open pages independent       events, SUM, drop compared;
 *                                             T8d ROBUST (V9, 02-algorithm 3.5): runs only
 *                                             when the accelerator has LOC_SEL, else SKIP)
 *                                          T9 cycles per page HW vs SW
 *
 * Prints PASS / FAIL per test and "RESULT: PASS" at the end (115200 8N1).
 * NOTE: writes flash pages 56..63. Reload the data set afterwards
 * (python -m isp.run load ...) before running ISP experiments.
 * ========================================================================== */
#include "types.h"
#include "ascii.h"
#include "uart.h"
#include "isp_defs.h"
#include "dma_hw.h"
#include "isp_sw.h"
#include "isp_hw.h"

#define REG32(a)   (*((volatile uint32_t *)(a)))
#define CNT        REG32(ISP_ADDR_CNT + ISP_CNT_READ)
#define CNT_RST    REG32(ISP_ADDR_CNT + ISP_CNT_RESET)
#define ACC(off)   REG32(ISP_ADDR_ACCEL + (off))
#define FW         ((volatile uint32_t *)ISP_ADDR_FLASH)
#define FH         ((volatile uint16_t *)ISP_ADDR_FLASH)
#define FB         ((volatile uint8_t *)ISP_ADDR_FLASH)

#define PG_RW      60          /* T2 */
#define PG_TR      61          /* T3, T4, T5 */
#define PG_DMA     62          /* T5, T6 */
#define PG_DATA    56          /* T8: pages 56..59 */
#define NPG        4

static int fails;

static void puts_(const char *s) { uwrite_int8s((const int8_t *)s); }
static void hex(uint32_t v)
{
    int8_t b[16];
    uwrite_int8s(uint32_to_ascii_hex(v, b, 16));
}
static void result(const char *name, int ok)
{
    puts_(ok ? "PASS " : "FAIL ");
    puts_(name);
    puts_("\r\n");
    if (!ok) fails++;
}
static void kv(const char *k, uint32_t v)
{
    puts_("     ");
    puts_(k);
    puts_(" = 0x");
    hex(v);
    puts_("\r\n");
}

/* ---------------------------------------------------------------- T8 data */
/* STAT coefficients (vectors/STAT/coef.txt, 02-algorithm 9) */
static const int16_t coef[ISP_NTAPS] = {
    315, 932, 1514, 2037, 2483, 2832, 3073, 3196,
    3196, 3073, 2832, 2483, 2037, 1514, 932, 315
};

static uint32_t lcg;
static int32_t rnd(void)                     /* uniform -1024 .. 1023 */
{
    lcg = lcg * 1103515245u + 12345u;
    return (int32_t)((lcg >> 16) & 0x7FF) - 1024;
}

static void make_data(void)
{
    uint32_t n, w;
    int16_t s0, s1;
    lcg = 20261111u;
    for (n = 0; n < NPG * ISP_PAGE_SAMPLES; n += 2) {
        int32_t v0 = rnd() + rnd(), v1 = rnd() + rnd();     /* triangle noise */
        uint32_t k0 = n & 1023, k1 = (n + 1) & 1023;        /* a pulse every 1024 */
        if (k0 >= 500 && k0 < 516) v0 += 2 * coef[15 - (k0 - 500)];
        if (k1 >= 500 && k1 < 516) v1 += 2 * coef[15 - (k1 - 500)];
        s0 = (int16_t)v0;
        s1 = (int16_t)v1;
        w = (uint16_t)s0 | ((uint32_t)(uint16_t)s1 << 16);  /* I7 packing */
        FW[PG_DATA * ISP_PAGE_WORDS + (n >> 1)] = w;
    }
}

static uint32_t xbuf[SW_BUF_LEN / 2];
static int32_t  ybuf[ISP_PAGE_SAMPLES];
static sw_ctx_t sw;
static hw_ctx_t hw;
static isp_event_t hw_ev[NPG][ISP_MAX_EV_PAGE];
static uint32_t hw_nev[NPG], hw_sum[NPG], hw_tau[NPG], hw_cand[NPG];

/* compare HW and SW on pages PG_DATA.., returns 1 if identical */
static int hw_vs_sw(int mode, uint16_t K, int32_t tau, uint32_t *t_hw, uint32_t *t_sw, uint32_t *nevt)
{
    int ok = 1;
    uint32_t j, e, t0, drop_sw = 0, total = 0;
    int16_t *xb = (int16_t *)xbuf;
    int16_t *x  = xb + SW_XPAD;

    hw_close_pages();
    t0 = CNT;
    hw_begin(&hw, mode, K, tau);
    for (j = 0; j < NPG; j++) {
        if (hw_detect_page(PG_DATA + j, j, &hw, j == NPG - 1)) { puts_("     HW timeout\r\n"); return 0; }
        hw_nev[j] = hw.nev;
        hw_sum[j] = hw.sum;
        hw_tau[j] = hw.tau_used;
        hw_cand[j] = hw.cand;
        for (e = 0; e < hw.nev; e++) hw_ev[j][e] = hw.ev[e];
    }
    *t_hw = CNT - t0;

    hw_close_pages();
    t0 = CNT;
    sw_begin(&sw, coef, mode, K, tau, ybuf, xb);
    for (j = 0; j < NPG; j++) {
        volatile uint32_t *src = FW + (PG_DATA + j) * ISP_PAGE_WORDS;
        uint32_t i;
        for (i = 0; i < ISP_PAGE_WORDS; i++) xbuf[SW_XPAD / 2 + i] = src[i];
        sw_detect_page(x, j, &sw, j == NPG - 1);
        sw_carry(x);
        if (sw.nev != hw_nev[j] || sw.tau_used != hw_tau[j] || sw.cand != hw_cand[j] ||
            (mode != ISP_MODE_FIXED && sw.sum != hw_sum[j]))
            ok = 0;
        for (e = 0; e < sw.nev && e < hw_nev[j]; e++)
            if (sw.ev[e].pos != hw_ev[j][e].pos || sw.ev[e].peak != hw_ev[j][e].peak)
                ok = 0;
        total += sw.nev;
        drop_sw += sw.drop;
    }
    *t_sw = CNT - t0;
    if (drop_sw != hw_drop()) ok = 0;
    *nevt = total;
    return ok;
}

int main(void)
{
    uint32_t a, b, t0, dt_new, dt_open, dt_close, v, i;
    int ok;

    puts_("\r\n==== Team 16 SoC self-test ====\r\n");

    /* T1 counter */
    a = CNT;
    for (i = 0; i < 100; i++) __asm__ volatile ("nop");
    b = CNT;
    result("T1 cycle counter counts", b > a);

    /* T2 flash writes: word, halfword, byte; read back as words */
    for (i = 0; i < 64; i++) FW[PG_RW * ISP_PAGE_WORDS + i] = 0xA5000000u + i * 0x01010101u;
    FH[(PG_RW * ISP_PAGE_BYTES + 8) >> 1] = 0xBEEF;                 /* low half of word 2 */
    FB[PG_RW * ISP_PAGE_BYTES + 15] = 0x7E;                          /* top byte of word 3 */
    ok = 1;
    for (i = 0; i < 64; i++) {
        uint32_t expv = 0xA5000000u + i * 0x01010101u;
        if (i == 2) expv = (expv & 0xFFFF0000u) | 0xBEEF;
        if (i == 3) expv = (expv & 0x00FFFFFFu) | 0x7E000000u;
        if (FW[PG_RW * ISP_PAGE_WORDS + i] != expv) ok = 0;
    }
    result("T2 flash AHB word/half/byte write, read back", ok);

    /* T3 tR on a new page (AHB): the first load stalls the core TR_CYCLES */
    hw_close_pages();
    t0 = CNT; v = FW[PG_TR * ISP_PAGE_WORDS + 5]; dt_new = CNT - t0;
    t0 = CNT; v += FW[PG_TR * ISP_PAGE_WORDS + 6]; dt_open = CNT - t0;
    kv("first load of a page (cycles)", dt_new);
    kv("next load, same page (cycles)", dt_open);
    result("T3 tR on a new page, no wait on the open page",
           dt_new >= ISP_TR_CYCLES && dt_new < ISP_TR_CYCLES + 100 && dt_open < 50);

    /* T4 CLOSE_PAGES -> tR again */
    hw_close_pages();
    t0 = CNT; v += FW[PG_TR * ISP_PAGE_WORDS + 7]; dt_close = CNT - t0;
    result("T4 FLASH_CTRL.CLOSE_PAGES closes the page", dt_close >= ISP_TR_CYCLES);

    /* T5 the DMA port opening page 62 does not close the AHB page 61 */
    for (i = 0; i < 16; i++) FW[PG_DMA * ISP_PAGE_WORDS + i] = 100 - 3 * i;
    hw_close_pages();
    v += FW[PG_TR * ISP_PAGE_WORDS];                        /* AHB: open 61 */
    dma_transfer(DMA_DIR_SRAM2PERI, PG_DMA * ISP_PAGE_BYTES, 16);   /* DMA: open 62 */
    t0 = CNT; v += FW[PG_TR * ISP_PAGE_WORDS + 9]; dt_open = CNT - t0;
    result("T5 AHB and DMA ports keep their own open page", dt_open < 50);

    /* T6 DMA flash <-> sorter, like P03 (16 values loaded in T5) */
    SORTER_START = 1;
    while ((SORTER_DONE & 1) == 0);
    dma_transfer(DMA_DIR_PERI2SRAM, PG_DMA * ISP_PAGE_BYTES + 64, 16);
    ok = 1;
    for (i = 0; i < 16; i++)
        if ((int32_t)FW[PG_DMA * ISP_PAGE_WORDS + 16 + i] != (int32_t)(100 - 3 * (15 - i))) ok = 0;
    result("T6 DMA flash -> sorter -> flash (sorted)", ok);

    /* T7 accelerator CSR */
    ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_RESET;
    ok = ACC(ISP_ACCEL_STATUS) == 0 && ACC(ISP_ACCEL_EVCNT) == 0 && ACC(ISP_ACCEL_DROP) == 0 &&
         ACC(ISP_ACCEL_SUM) == 0 && ACC(ISP_ACCEL_NSAMP) == 0 && ACC(ISP_ACCEL_CTRL) == 0;
    ACC(ISP_ACCEL_TAU) = 1234;
    ok = ok && ACC(ISP_ACCEL_TAU) == 1234;
    ACC(ISP_ACCEL_COEF0 + 4) = (uint32_t)-5;
    ok = ok && ACC(ISP_ACCEL_COEF0 + 4) == 0xFFFFFFFBu;           /* sign-extended */
    ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_ARM_STATS | ISP_ACCEL_CTRL_ARM_DETECT;   /* 2 bits */
    ok = ok && (ACC(ISP_ACCEL_STATUS) & ISP_ACCEL_ST_BUSY) == 0;   /* -> ignored */
    result("T7 accelerator CSR reset values, TAU, COEF sign extension, 2-bit CTRL ignored", ok);

    /* T8 HW_ISP == SW_ISP on synthetic data (pages 56..59) */
    make_data();
    hw_set_coef(coef);
    {
        uint32_t th, ts, ne;
        ok = hw_vs_sw(ISP_MODE_ADAPTIVE, 1283, 0, &th, &ts, &ne);
        kv("ADAPTIVE K=1283: events", ne);
        kv("  HW cycles (4 pages)", th);
        kv("  SW cycles (4 pages)", ts);
        result("T8a HW_ISP == SW_ISP, ADAPTIVE (events, SUM, tau, drop)", ok && ne > 0);
        ok = hw_vs_sw(ISP_MODE_FIXED, 0, 1000, &th, &ts, &ne);
        kv("FIXED tau=1000: events", ne);
        result("T8b HW_ISP == SW_ISP, FIXED", ok && ne > 0);
        ok = hw_vs_sw(ISP_MODE_FIXED, 0, 0, &th, &ts, &ne);
        kv("FIXED tau=0: events (page limit 64)", ne);
        kv("  dropped", hw_drop());
        result("T8c HW_ISP == SW_ISP, FIXED tau=0 (FIFO limit / drop)", ok && hw_drop() > 0);

        /* T8d ROBUST (V9): only if LOC_SEL exists (reads back what was written) */
        ACC(ISP_ACCEL_LOC_SEL) = 3;
        v = ACC(ISP_ACCEL_LOC_SEL);
        ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_RESET;            /* LOC_SEL back to 0 */
        if (v != 3) {
            puts_("SKIP T8d HW_ISP == SW_ISP, ROBUST (accelerator without V9 registers)\r\n");
        } else {
            ok = hw_vs_sw(ISP_MODE_ROBUST, 1283, 0, &th, &ts, &ne);
            kv("ROBUST K=1283: events", ne);
            kv("  candidates, page 0 in bits 3:0", hw_cand[0] | hw_cand[1] << 4 |
               hw_cand[2] << 8 | hw_cand[3] << 12);
            kv("  HW cycles (4 pages)", th);
            kv("  SW cycles (4 pages)", ts);
            result("T8d HW_ISP == SW_ISP, ROBUST (events, S_c*, cand, tau, drop)", ok && ne > 0);
        }
    }

    (void)v;
    puts_(fails ? "RESULT: FAIL\r\n" : "RESULT: PASS\r\n");
    puts_("(flash pages 56..63 were overwritten: reload the data set)\r\n");
    while (1);
    return 0;
}
