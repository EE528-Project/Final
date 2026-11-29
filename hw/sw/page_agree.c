/* ============================================================================
 * page_agree.c — exact one-page answers on the SoC (revision round 2, 2026-11-30).
 *
 * The property the letter claims: the events of page j from a one-page request equal page j of the
 * whole request, when the one-page request starts the filter from the 15 samples before page j
 * (the read model's H read; ACCEL_HIST, request flag DETECT_FLAG_HISTORY) and events are closed at
 * page ends (PAGE_SCOPED_EVENTS). Runs the same in Verilator (tb_soc_console) and on the board.
 *
 * Data: 8 synthetic pages at flash pages 40..47: noise whose level changes per page, a baseline step
 * inside page 3, a pulse at sample 500 of every page, pulses straddling the ends of pages 1, 4 and 6,
 * and a dense pulse train in page 5. Same 16-tap front-end and ROBUST k = 4 as bench_page.
 * Checks, for every page j:
 *   A  HW one-page request with history == page j of the HW whole request (pos, peak)
 *   B  SW one-page request with history == the same
 *   C  (control, not a failure) HW one-page request without history: pages that differ
 * Prints "RESULT: PASS" when A and B hold on all pages and the whole request has events.
 * NOTE: writes flash pages 40..47.
 * ========================================================================== */

#include "types.h"
#include "ascii.h"
#include "uart.h"
#include "isp_defs.h"
#include "dma_hw.h"
#include "isp_sw.h"
#include "isp_hw.h"

#define REG32(a)   (*((volatile uint32_t *)(a)))
#define FW         ((volatile uint32_t *)ISP_ADDR_FLASH)
#define PG0        40
#define NPG        8
#define K_ROBUST   1283                       /* k = 4.0 in Q8.8 */
#define MAXEV      ISP_MAX_EV_PAGE

static void puts_(const char *s) { uwrite_int8s((const int8_t *)s); }
static void kv(const char *k, uint32_t v)   /* hex: the core has no divider (check_image) */
{
    int8_t b[16];
    puts_("PAGEAGREE "); puts_(k); puts_(" = 0x");
    uwrite_int8s(uint32_to_ascii_hex(v, b, 16));
    puts_("\r\n");
}

static const int16_t coef[ISP_NTAPS] = {
    315, 932, 1514, 2037, 2483, 2832, 3073, 3196,
    3196, 3073, 2832, 2483, 2037, 1514, 932, 315
};

static uint32_t lcg;
static int32_t rnd(void) { lcg = lcg * 1103515245u + 12345u; return (int32_t)((lcg >> 16) & 0x7FF) - 1024; }

static int32_t pulse(uint32_t k, uint32_t at)          /* half-sine pulse (front-end matched), 16 samples */
{
    return (k >= at && k < at + 16) ? 2 * coef[15 - (k - at)] : 0;
}

static void make_data(void)
{
    static const uint8_t level[NPG] = { 1, 2, 1, 1, 3, 1, 2, 1 };   /* noise level per page (x rnd) */
    uint32_t n;
    lcg = 20261130u;
    for (n = 0; n < NPG * ISP_PAGE_SAMPLES; n += 2) {
        int32_t v[2];
        uint32_t i;
        for (i = 0; i < 2; i++) {
            uint32_t m = n + i, pg = m >> 11, k = m & (ISP_PAGE_SAMPLES - 1);
            int32_t s = ((rnd() + rnd()) * level[pg]) >> 1;
            s += pulse(k, 500);
            if (pg == 3 && k >= 1200) s += 3000;                     /* baseline step inside page 3 */
            if ((pg == 1 || pg == 4 || pg == 6) && k >= 2040) s += pulse(k, 2040);   /* straddles the page end */
            if ((pg == 2 || pg == 5 || pg == 7) && k < 8) s += pulse(k + 8, 0);     /* its tail on the next page */
            if (pg == 5 && k >= 1024 && ((k - 1024) & 63) < 16) s += pulse((k - 1024) & 63, 0);
            v[i] = s;
        }
        FW[PG0 * ISP_PAGE_WORDS + (n >> 1)] = (uint16_t)(int16_t)v[0] | ((uint32_t)(uint16_t)(int16_t)v[1] << 16);
    }
}

static uint32_t xbuf[SW_BUF_LEN / 2];
static int32_t  ybuf[ISP_PAGE_SAMPLES];
static sw_ctx_t sw;
static hw_ctx_t hw;
static uint32_t ref_n[NPG];
static isp_event_t ref[NPG][MAXEV];

static void copy_page(uint32_t pg, uint32_t *dst)
{
    uint32_t i;
    for (i = 0; i < ISP_PAGE_WORDS; i++) dst[i] = FW[pg * ISP_PAGE_WORDS + i];
}

static int same(uint32_t j, const isp_event_t *ev, uint32_t nev)
{
    uint32_t e;
    if (nev != ref_n[j]) return 0;
    for (e = 0; e < nev; e++)
        if (ev[e].pos + j * ISP_PAGE_SAMPLES != ref[j][e].pos || ev[e].peak != ref[j][e].peak) return 0;
    return 1;
}

int main(void)
{
    int16_t *xb = (int16_t *)xbuf, *x = xb + SW_XPAD;
    uint32_t *xw = xbuf + SW_XPAD / 2;
    uint32_t j, e, ne = 0, okA = 0, okB = 0, diffC = 0;
    int16_t h15[ISP_NTAPS - 1];

    puts_("\r\n==== page_agree (ROBUST, 8 pages, one-page vs whole request) ====\r\n");
    make_data();
    hw_set_coef(coef);

    /* whole request on the accelerator: the reference */
    hw_close_pages();
    hw_begin(&hw, ISP_MODE_ROBUST, K_ROBUST, 0);
    for (j = 0; j < NPG; j++) {
        if (hw_detect_page(PG0 + j, j, &hw, j == NPG - 1)) { puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1); }
        ref_n[j] = hw.nev;
        for (e = 0; e < hw.nev; e++) ref[j][e] = hw.ev[e];
        ne += hw.nev;
    }

    for (j = 0; j < NPG; j++) {
        /* A: accelerator, one page, history from page j - 1 */
        hw_close_pages();
        hw_begin(&hw, ISP_MODE_ROBUST, K_ROBUST, 0);
        if (j > 0) { hw_read_history(PG0 + j, h15); hw_set_history(h15); }
        if (hw_detect_page(PG0 + j, 0, &hw, 1)) { puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1); }
        okA += same(j, hw.ev, hw.nev);

        /* B: firmware, one page, history from page j - 1 */
        sw_begin(&sw, coef, ISP_MODE_ROBUST, K_ROBUST, 0, ybuf, xb);
        if (j > 0) { copy_page(PG0 + j - 1, xw); sw_carry(x); }
        copy_page(PG0 + j, xw);
        sw_detect_page(x, 0, &sw, 1);
        okB += same(j, sw.ev, sw.nev);

        /* C: control, accelerator one page without history */
        if (j > 0) {
            hw_close_pages();
            hw_begin(&hw, ISP_MODE_ROBUST, K_ROBUST, 0);
            if (hw_detect_page(PG0 + j, 0, &hw, 1)) { puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1); }
            diffC += !same(j, hw.ev, hw.nev);
        }
    }

    kv("pages", NPG);
    kv("events_whole_request", ne);
    kv("hw_one_page_with_history_agree", okA);
    kv("sw_one_page_with_history_agree", okB);
    kv("hw_one_page_without_history_differ", diffC);
    puts_(okA == NPG && okB == NPG && ne > 0 ? "RESULT: PASS\r\n" : "RESULT: FAIL\r\n");
    while (1);
    return 0;
}
