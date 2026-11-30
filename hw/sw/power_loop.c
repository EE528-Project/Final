/* ============================================================================
 * power_loop.c — phases for the board power measurement (R4, 2026-11-30; read with the on-board current sensors
 * through the XADC over JTAG, host/tools/xadc_log.tcl, or a USB current meter).
 *
 * Flash pages 0 .. 63: a synthetic signal (bench_page's generator over all pages). After "POWER READY" and a
 * 5-second pause, each phase runs PHASE_S seconds (cycle counter, ISP_CPU_HZ) and the cycle of phases repeats
 * NREP times. The program prints
 *   "POWER <rep> <phase> START"                      when a phase begins
 *   "POWER <rep> <phase> END <pages> <cycles>"       when it ends (hex)
 * so the host (host/tools/power_run.py) timestamps every phase. Phases:
 *   0 idle      the core spins on the cycle counter (accelerator and DMA idle)
 *   1 hw_pact   accelerator PACT (ROBUST, k = 4): 64-page requests back to back
 *   2 hw_rm     accelerator RUNNING (Tb 128, Ts 2,048, k = 4), L = 0: 64-page requests
 *   3 hw_rm_L2  accelerator RUNNING with lookback L = 2 (02-algorithm 3.6.1, history flag): one run per page
 *   4 fw_pact   PACT in firmware (sw_detect_page, ROBUST): 64-page requests
 *   5 hw_rm_rev accelerator RUNNING with the backward-pass start (02-algorithm 3.6.3, RM_CTL.REV): 64-page requests
 *   6 hw_rm_slt accelerator RUNNING, L = 2 on the three state slots (3.6.2, history flag): pages 2 .. 63 as one run
 *   7 poll      the core reads the accelerator STATUS register in a loop, accelerator idle (baseline of the
 *               accelerator phases, whose core polls STATUS while the datapath works; X54, 2026-11-30)
 * Ends with "RESULT: PASS" (or "RESULT: FAIL" on an accelerator timeout).
 * NOTE: overwrites flash pages 0 .. 63.
 * ========================================================================== */
#include "types.h"
#include "ascii.h"
#include "uart.h"
#include "isp_defs.h"
#include "dma_hw.h"
#include "isp_sw.h"
#include "isp_hw.h"

#define REG32(a)   (*((volatile uint32_t *)(a)))
#define ACCSTAT    REG32(ISP_ADDR_ACCEL + ISP_ACCEL_STATUS)
#define CNT        REG32(ISP_ADDR_CNT + ISP_CNT_READ)
#define FW         ((volatile uint32_t *)ISP_ADDR_FLASH)
#define NPG        ISP_FLASH_PAGES
#define PHASE_S    30u
#define NREP       3u
#define NPHASE     8u
#define K4         1283u                      /* k = 4.0 in Q8.8 */
#define TAU_RM     (7u | (11u << ISP_RM_TAU_SS_LSB))                         /* Tb 128, Ts 2,048 */
#define TAU_RM_L2  (TAU_RM | (2u << ISP_RM_TAU_L_LSB))
#define TAU_RM_REV (TAU_RM | ISP_RM_TAU_REV)

static void puts_(const char *s) { uwrite_int8s((const int8_t *)s); }
static void hex_(uint32_t v)
{
    int8_t b[16];
    puts_("0x");
    uwrite_int8s(uint32_to_ascii_hex(v, b, 16));
}

static const int16_t coef[ISP_NTAPS] = {
    315, 932, 1514, 2037, 2483, 2832, 3073, 3196,
    3196, 3073, 2832, 2483, 2037, 1514, 932, 315
};

static uint32_t lcg;
static int32_t rnd(void) { lcg = lcg * 1103515245u + 12345u; return (int32_t)((lcg >> 16) & 0x7FF) - 1024; }

static void make_data(void)                  /* bench_page's generator, all flash pages */
{
    uint32_t n, w;
    lcg = 20261130u;
    for (n = 0; n < NPG * ISP_PAGE_SAMPLES; n += 2) {
        int32_t v0 = rnd() + rnd(), v1 = rnd() + rnd();
        uint32_t k0 = n & 1023, k1 = (n + 1) & 1023;
        if (k0 >= 500 && k0 < 516) v0 += 2 * coef[15 - (k0 - 500)];
        if (k1 >= 500 && k1 < 516) v1 += 2 * coef[15 - (k1 - 500)];
        w = (uint16_t)(int16_t)v0 | ((uint32_t)(uint16_t)(int16_t)v1 << 16);
        FW[n >> 1] = w;
    }
}

static uint32_t xbuf[SW_BUF_LEN / 2];
static int32_t  ybuf[ISP_PAGE_SAMPLES];
static sw_ctx_t sw;
static hw_ctx_t hw;

static void fail(void) { puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1); }
static void no_emit(uint32_t j, const hw_ctx_t *c) { (void)j; (void)c; }

static void copy_page(uint32_t pg)
{
    volatile uint32_t *src = FW + pg * ISP_PAGE_WORDS;
    uint32_t i;
    for (i = 0; i < ISP_PAGE_WORDS; i++) xbuf[SW_XPAD / 2 + i] = src[i];
}

/* one unit of work for phase ph; returns the pages processed (answers produced) */
static uint32_t work(uint32_t ph)
{
    int16_t *xb = (int16_t *)xbuf, *x = xb + SW_XPAD;
    uint32_t j, d = 0;
    switch (ph) {
    case 1:
    case 2:
        hw_close_pages();
        hw_begin(&hw, ph == 1 ? ISP_MODE_ROBUST : ISP_MODE_RUNNING, K4, ph == 1 ? 0 : (int32_t)TAU_RM);
        for (j = 0; j < NPG; j++)
            if (hw_detect_page(j, j, &hw, j == NPG - 1)) fail();
        return NPG;
    case 3:
        hw_close_pages();
        hw_begin(&hw, ISP_MODE_RUNNING, K4, (int32_t)TAU_RM_L2);
        for (j = 2; j < NPG; j++)
            if (hw_detect_page_lookback(j, j - 2, &hw, 1, &d)) fail();
        return NPG - 2;
    case 5:
        hw_close_pages();
        hw_begin(&hw, ISP_MODE_RUNNING, K4, (int32_t)TAU_RM_REV);
        for (j = 0; j < NPG; j++)
            if (hw_detect_page(j, j, &hw, j == NPG - 1)) fail();
        return NPG;
    case 6:
        hw_close_pages();
        hw_begin(&hw, ISP_MODE_RUNNING, K4, (int32_t)TAU_RM_L2);
        if (hw_detect_range_staggered(2, NPG - 2, &hw, &d, no_emit)) fail();
        return NPG - 2;
    case 7:
        for (j = 0; j < 4096u; j++)
            d += ACCSTAT;
        return d == 0xFFFFFFFFu;            /* keeps the reads; answers no page */
    case 4:
        hw_close_pages();
        for (j = 0; j < SW_XPAD; j++) xb[j] = 0;
        sw_begin(&sw, coef, ISP_MODE_ROBUST, K4, 0, ybuf, xb);
        for (j = 0; j < NPG; j++) {
            copy_page(j);
            sw_detect_page(x, j, &sw, j == NPG - 1);
            sw_carry(x);
        }
        return NPG;
    default:
        return 0;
    }
}

int main(void)
{
    const uint32_t phase_cyc = PHASE_S * ISP_CPU_HZ;
    uint32_t r, ph, t0, pages;
    make_data();
    hw_set_coef(coef);
    puts_("\r\nPOWER READY\r\n");
    t0 = CNT;
    while (CNT - t0 < 5u * ISP_CPU_HZ) ;
    for (r = 0; r < NREP; r++) {
        for (ph = 0; ph < NPHASE; ph++) {
            puts_("POWER "); hex_(r); puts_(" "); hex_(ph); puts_(" START\r\n");
            pages = 0;
            t0 = CNT;
            while (CNT - t0 < phase_cyc)
                pages += work(ph);
            t0 = CNT - t0;
            puts_("POWER "); hex_(r); puts_(" "); hex_(ph); puts_(" END "); hex_(pages); puts_(" "); hex_(t0); puts_("\r\n");
        }
    }
    puts_("RESULT: PASS\r\n");
    while (1);
    return 0;
}
