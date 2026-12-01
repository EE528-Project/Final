/* ============================================================================
 * bench_page.c — per-page core cycles on the final SoC (autorun T2, 2026-11-29).
 *
 * Same 4 synthetic pages as soc_selftest T8 (flash pages 56..59), same 16-tap
 * front-end. Measures, per page, with the cycle counter (50 MHz):
 *   B1 PACT on the accelerator (ROBUST): elapsed cycles, and the part the core
 *      spends polling DMA / accelerator (hw_wait_cycles, ISP_HW_PROFILE build)
 *   B2 PACT in firmware (sw_detect_page, ROBUST): copy page from flash + detect
 *   B3 running-mean detector in firmware (X2 'running mean/dev', Tb = 32,
 *      Ts = 512, integer EMA): copy page from flash + FIR + detect
 *   B4 the accelerator's RUNNING mode (v3, 02-algorithm 3.6; Tb = 32, Ts = 512 as B3, K = 1283):
 *      elapsed and polling cycles (X28, 2026-11-30)
 * Checks: B1 events == B2 events (bit-exact). Prints "RESULT: PASS".
 * NOTE: writes flash pages 56..59.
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
#define FW         ((volatile uint32_t *)ISP_ADDR_FLASH)
#define PG_DATA    56
#define NPG        4
#define K_ROBUST   1283                       /* k = 4.0 in Q8.8 */

extern uint32_t hw_wait_cycles;              /* isp_hw.c, ISP_HW_PROFILE */

static void puts_(const char *s) { uwrite_int8s((const int8_t *)s); }
static void kv(const char *k, uint32_t v)   /* hex: the core has no divider (check_image) */
{
    int8_t b[16];
    puts_("BENCH "); puts_(k); puts_(" = 0x");
    uwrite_int8s(uint32_to_ascii_hex(v, b, 16));
    puts_("\r\n");
}

static const int16_t coef[ISP_NTAPS] = {
    315, 932, 1514, 2037, 2483, 2832, 3073, 3196,
    3196, 3073, 2832, 2483, 2037, 1514, 932, 315
};

static uint32_t lcg;
static int32_t rnd(void) { lcg = lcg * 1103515245u + 12345u; return (int32_t)((lcg >> 16) & 0x7FF) - 1024; }

static void make_data(void)                  /* identical to soc_selftest T8 */
{
    uint32_t n, w;
    lcg = 20261111u;
    for (n = 0; n < NPG * ISP_PAGE_SAMPLES; n += 2) {
        int32_t v0 = rnd() + rnd(), v1 = rnd() + rnd();
        uint32_t k0 = n & 1023, k1 = (n + 1) & 1023;
        if (k0 >= 500 && k0 < 516) v0 += 2 * coef[15 - (k0 - 500)];
        if (k1 >= 500 && k1 < 516) v1 += 2 * coef[15 - (k1 - 500)];
        w = (uint16_t)(int16_t)v0 | ((uint32_t)(uint16_t)(int16_t)v1 << 16);
        FW[PG_DATA * ISP_PAGE_WORDS + (n >> 1)] = w;
    }
}

static uint32_t xbuf[SW_BUF_LEN / 2];
static int32_t  ybuf[ISP_PAGE_SAMPLES];
static sw_ctx_t sw;
static hw_ctx_t hw;
static uint32_t hw_nev[NPG];
static isp_event_t hw_ev[NPG][ISP_MAX_EV_PAGE];

/* running mean / mean-absolute-deviation detector (X2 D2, Tb = 32, Ts = 512) */
static int32_t rm_b, rm_s, rm_open;
static uint32_t rm_events;
static void rm_page(const int16_t *x)        /* x[-15..-1] = history, x[0..P-1] = page */
{
    uint32_t n;
    for (n = 0; n < ISP_PAGE_SAMPLES; n++) {
        int32_t acc = 0, y, d, ad;
        uint32_t i;
        for (i = 0; i < ISP_NTAPS; i++) acc += (int32_t)coef[i] * x[(int32_t)n - (int32_t)i];
        y = acc >> 15;
        rm_b += (y - rm_b) >> 5;                                   /* EMA location, Tb = 32 */
        d = y - rm_b;
        ad = d < 0 ? -d : d;
        rm_s += (ad - rm_s) >> 9;                                  /* EMA scale, Ts = 512 */
        if ((d << 8) > K_ROBUST * (rm_s + 1)) { if (!rm_open) { rm_open = 1; rm_events++; } }
        else rm_open = 0;
    }
}

/* X83: the same detector, optimized: FIR fully unrolled with the coefficients as local constants, O3 */
static uint32_t rm2_events;
static int32_t rm2_b, rm2_s, rm2_open;
__attribute__((optimize("O3")))
static void rm_page_opt(const int16_t *x)
{
    const int32_t c0 = coef[0], c1 = coef[1], c2 = coef[2], c3 = coef[3], c4 = coef[4], c5 = coef[5], c6 = coef[6],
                  c7 = coef[7], c8 = coef[8], c9 = coef[9], c10 = coef[10], c11 = coef[11], c12 = coef[12],
                  c13 = coef[13], c14 = coef[14], c15 = coef[15];
    int32_t b = rm2_b, s = rm2_s, open = rm2_open;
    uint32_t ev = rm2_events, n;
    const int16_t *p = x;
    for (n = 0; n < ISP_PAGE_SAMPLES; n++, p++) {
        int32_t acc = c0 * p[0] + c1 * p[-1] + c2 * p[-2] + c3 * p[-3] + c4 * p[-4] + c5 * p[-5] + c6 * p[-6]
                    + c7 * p[-7] + c8 * p[-8] + c9 * p[-9] + c10 * p[-10] + c11 * p[-11] + c12 * p[-12]
                    + c13 * p[-13] + c14 * p[-14] + c15 * p[-15];
        int32_t y = acc >> 15, d, ad;
        b += (y - b) >> 5;
        d = y - b;
        ad = d < 0 ? -d : d;
        s += (ad - s) >> 9;
        if ((d << 8) > K_ROBUST * (s + 1)) { if (!open) { open = 1; ev++; } }
        else open = 0;
    }
    rm2_b = b; rm2_s = s; rm2_open = open; rm2_events = ev;
}

/* X87: staggered lookback L = 2 (3.6.2) over the bench pages: cycles per answered page */
static uint32_t ne_st;
static void emit_count(uint32_t j, const hw_ctx_t *c) { (void)j; ne_st += c->nev; }

static void copy_page(uint32_t pg)
{
    volatile uint32_t *src = FW + pg * ISP_PAGE_WORDS;
    uint32_t i;
    for (i = 0; i < ISP_PAGE_WORDS; i++) xbuf[SW_XPAD / 2 + i] = src[i];
}

int main(void)
{
    int16_t *xb = (int16_t *)xbuf, *x = xb + SW_XPAD;
    uint32_t j, e, t0, t_hw = 0, t_wait = 0, t_sw = 0, t_rm = 0, t_rm2 = 0, ok = 1, ne = 0, t_hr = 0, t_hrw = 0, ne_hr = 0;

    puts_("\r\n==== bench_page (ROBUST, 4 pages) ====\r\n");
    make_data();
    hw_set_coef(coef);

    /* B1 accelerator */
    hw_close_pages();
    hw_wait_cycles = 0;
    hw_begin(&hw, ISP_MODE_ROBUST, K_ROBUST, 0);
    t0 = CNT;
    for (j = 0; j < NPG; j++) {
        if (hw_detect_page(PG_DATA + j, j, &hw, j == NPG - 1)) { puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1); }
        hw_nev[j] = hw.nev;
        for (e = 0; e < hw.nev; e++) hw_ev[j][e] = hw.ev[e];
    }
    t_hw = CNT - t0;
    t_wait = hw_wait_cycles;

    /* B4 accelerator, RUNNING mode */
    hw_close_pages();
    hw_wait_cycles = 0;
    hw_begin(&hw, ISP_MODE_RUNNING, K_ROBUST, 5 | (9 << ISP_RM_TAU_SS_LSB));
    t0 = CNT;
    for (j = 0; j < NPG; j++) {
        if (hw_detect_page(PG_DATA + j, j, &hw, j == NPG - 1)) { puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1); }
        ne_hr += hw.nev;
    }
    t_hr = CNT - t0;
    t_hrw = hw_wait_cycles;

    /* X87: staggered lookback, L = 2, three slots (folding build: detect pass NS times longer) */
    {
        uint32_t dl = 0, t1;
        hw_close_pages();
        hw_begin(&hw, ISP_MODE_RUNNING, K_ROBUST, 5 | (9 << ISP_RM_TAU_SS_LSB) | (2u << ISP_RM_TAU_L_LSB));
        ne_st = 0;
        t1 = CNT;
        if (hw_detect_range_staggered(PG_DATA + 2, NPG - 2, &hw, &dl, emit_count)) { puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1); }
        kv("hw_staggered_L2_cycles_per_page_read", (CNT - t1) / NPG);   /* 4 pages read (2 warm-up + 2 answered) */
        kv("events_hw_staggered_L2", ne_st);
    }

    /* B2 PACT firmware */
    hw_close_pages();
    sw_begin(&sw, coef, ISP_MODE_ROBUST, K_ROBUST, 0, ybuf, xb);
    t0 = CNT;
    for (j = 0; j < NPG; j++) {
        copy_page(PG_DATA + j);
        sw_detect_page(x, j, &sw, j == NPG - 1);
        sw_carry(x);
        if (sw.nev != hw_nev[j]) ok = 0;
        for (e = 0; e < sw.nev && e < hw_nev[j]; e++)
            if (sw.ev[e].pos != hw_ev[j][e].pos || sw.ev[e].peak != hw_ev[j][e].peak) ok = 0;
        ne += sw.nev;
    }
    t_sw = CNT - t0;

    /* B3 running-mean firmware */
    hw_close_pages();
    for (j = 0; j < SW_XPAD; j++) xb[j] = 0;
    rm_b = 0; rm_s = 0; rm_open = 0; rm_events = 0;
    t0 = CNT;
    for (j = 0; j < NPG; j++) {
        copy_page(PG_DATA + j);
        rm_page(x);
        for (e = 0; e < ISP_NTAPS - 1; e++) xb[SW_XPAD - (ISP_NTAPS - 1) + e] = x[ISP_PAGE_SAMPLES - (ISP_NTAPS - 1) + e];
    }
    t_rm = CNT - t0;

    /* X83: optimized running-mean firmware */
    for (j = 0; j < SW_XPAD; j++) xb[j] = 0;
    rm2_b = 0; rm2_s = 0; rm2_open = 0; rm2_events = 0;
    t0 = CNT;
    for (j = 0; j < NPG; j++) {
        copy_page(PG_DATA + j);
        rm_page_opt(x);
        for (e = 0; e < ISP_NTAPS - 1; e++) xb[SW_XPAD - (ISP_NTAPS - 1) + e] = x[ISP_PAGE_SAMPLES - (ISP_NTAPS - 1) + e];
    }
    t_rm2 = CNT - t0;

    kv("pages", NPG);
    kv("events_pact", ne);
    kv("events_running_mean", rm_events);
    kv("hw_cycles_per_page", t_hw / NPG);
    kv("hw_core_poll_cycles_per_page", t_wait / NPG);
    kv("hw_core_active_cycles_per_page", (t_hw - t_wait) / NPG);
    kv("pact_fw_cycles_per_page", t_sw / NPG);
    kv("events_hw_running", ne_hr);
    kv("hw_running_cycles_per_page", t_hr / NPG);
    kv("hw_running_core_active_cycles_per_page", (t_hr - t_hrw) / NPG);
    kv("running_mean_fw_cycles_per_page", t_rm / NPG);
    kv("running_mean_fw_opt_cycles_per_page", t_rm2 / NPG);
    kv("events_running_mean_opt", rm2_events);
    puts_(ok && ne > 0 ? "RESULT: PASS\r\n" : "RESULT: FAIL\r\n");
    while (1);
    return 0;
}
