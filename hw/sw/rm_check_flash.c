/* ============================================================================
 * rm_check_flash.c — accelerator RUNNING mode on recorded signals (X28, 2026-11-30).
 *
 * Data already in the flash (Verilator: tb_soc_console +FLASH=<memh>, built by host/exp2/x28_rtl.py from the
 * evaluation trials). Flash layout: pages 0 .. N-1 = the trial's samples (N <= 63), page 63 = metadata:
 *   word 0..7  : the 16 filter coefficients, two per word (low half = h[2i])
 *   word 8     : N (pages)
 *   word 9     : K (Q8.8)
 *   word 10    : RUNNING tau field sb | ss << RM_TAU_SS_LSB | L << RM_TAU_L_LSB (02-algorithm 3.6, 3.6.1)
 * 1. HW whole request (pages 0 .. N-1, RUNNING): every event printed as "RMEV <page> <pos> <peak>" (hex) for the
 *    host's comparison with the reference model.
 * 2. For every page j: HW one-page request with the history read == page j of the whole request (pos, peak).
 * L > 0 (lookback, 3.6.1, 2026-11-30): both use hw_detect_page_lookback with the history flag (each page from its own
 * run starting at max(0, j - L)); 2. then checks that the answer does not depend on the request's shape.
 * ========================================================================== */

#include "types.h"
#include "ascii.h"
#include "uart.h"
#include "isp_defs.h"
#include "dma_hw.h"
#include "isp_sw.h"
#include "isp_hw.h"

#define FW         ((volatile uint32_t *)ISP_ADDR_FLASH)
#define META       (ISP_FLASH_PAGES - 1)
#define MAXPG      (ISP_FLASH_PAGES - 1)
#define MAXEV      ISP_MAX_EV_PAGE

static void puts_(const char *s) { uwrite_int8s((const int8_t *)s); }
static void hex_(uint32_t v)
{
    int8_t b[16];
    puts_("0x");
    uwrite_int8s(uint32_to_ascii_hex(v, b, 16));
}
static void kv(const char *k, uint32_t v)
{
    puts_("RMCHECK "); puts_(k); puts_(" = "); hex_(v); puts_("\r\n");
}

/* shift-subtract divide (the core has no divider; 3.6.4 schedule only) */
static uint32_t udiv_(uint32_t n, uint32_t d, uint32_t *rem)
{
    uint32_t q = 0, r = 0;
    int b;
    for (b = 31; b >= 0; b--) {
        r = (r << 1) | ((n >> b) & 1u);
        if (r >= d) { r -= d; q |= 1u << b; }
    }
    if (rem) *rem = r;
    return q;
}

static int16_t coef[ISP_NTAPS];
static hw_ctx_t hw;
static uint32_t ref_n[MAXPG];
static isp_event_t ref[MAXPG][MAXEV];

static uint32_t ne_tot;
static void emit_ref(uint32_t j, const hw_ctx_t *c)          /* staggered whole request: record and print */
{
    uint32_t e;
    ref_n[j] = c->nev;
    for (e = 0; e < c->nev; e++) {
        ref[j][e] = c->ev[e];
        puts_("RMEV "); hex_(j); puts_(" "); hex_(c->ev[e].pos); puts_(" "); hex_((uint32_t)c->ev[e].peak); puts_("\r\n");
    }
    ne_tot += c->nev;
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
    uint32_t i, j, e, ne = 0, ok = 0, npg, K, f, dl = 0, d1 = 0, st, L0;
    int lb;
    int16_t h15[ISP_NTAPS - 1];

    for (i = 0; i < ISP_NTAPS / 2; i++) {
        uint32_t w = FW[META * ISP_PAGE_WORDS + i];
        coef[2 * i] = (int16_t)(w & 0xFFFFu);
        coef[2 * i + 1] = (int16_t)(w >> 16);
    }
    npg = FW[META * ISP_PAGE_WORDS + 8];
    K = FW[META * ISP_PAGE_WORDS + 9];
    f = FW[META * ISP_PAGE_WORDS + 10];
    st = FW[META * ISP_PAGE_WORDS + 11];                                      /* 3.6.4 stagger (0, 1: off) */
    L0 = (f >> ISP_RM_TAU_L_LSB) & ISP_RM_L_MAX;
    if (npg < 1 || npg > MAXPG) { puts_("bad metadata\r\nRESULT: FAIL\r\n"); while (1); }
    hw_set_coef(coef);

    hw_close_pages();
    hw_begin(&hw, ISP_MODE_RUNNING, (uint16_t)K, (int32_t)f);
    lb = ((f >> ISP_RM_TAU_L_LSB) & ISP_RM_L_MAX) != 0;
    if (lb && st >= 2u) {                                                    /* 3.6.4: whole request, stagger st */
        ne_tot = 0;
        if (hw_detect_range_stagger(0, npg, &hw, st, &dl, emit_ref)) { puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1); }
        ne = ne_tot;
        kv("stagger", st);
        j = npg;
    } else if (lb && ((f >> ISP_RM_TAU_L_LSB) & ISP_RM_L_MAX) < ISP_RM_SLOTS) {      /* 3.6.2: whole request, three slots */
        ne_tot = 0;
        if (hw_detect_range_staggered(0, npg, &hw, &dl, emit_ref)) { puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1); }
        ne = ne_tot;
        kv("staggered", 1);
        j = npg;                                                              /* skip the per-page loop below */
    } else
        j = 0;
    for (; j < npg; j++) {
        if (lb ? hw_detect_page_lookback(j, j, &hw, 1, &dl) : hw_detect_page(j, j, &hw, j == npg - 1)) {
            puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1);
        }
        ref_n[j] = hw.nev;
        for (e = 0; e < hw.nev; e++) {
            ref[j][e] = hw.ev[e];
            puts_("RMEV "); hex_(j); puts_(" "); hex_(hw.ev[e].pos); puts_(" "); hex_((uint32_t)hw.ev[e].peak); puts_("\r\n");
        }
        ne += hw.nev;
    }
    for (j = 0; j < npg; j++) {
        hw_close_pages();
        hw_begin(&hw, ISP_MODE_RUNNING, (uint16_t)K, (int32_t)f);
        if (lb && st >= 2u) {                                                /* 3.6.4 page j == lookback L_j = j - c(j) */
            uint32_t cj = (j >= L0) ? st * udiv_(j - L0, st, 0) : 0u;
            hw.tau = (int32_t)(((uint32_t)hw.tau & ~((uint32_t)ISP_RM_L_MAX << ISP_RM_TAU_L_LSB)) | ((j - cj) << ISP_RM_TAU_L_LSB));
            if (hw_detect_page_lookback(j, 0, &hw, 1, &d1)) { puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1); }
        } else if (lb) {
            if (hw_detect_page_lookback(j, 0, &hw, 1, &d1)) { puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1); }
        } else {
            if (j > 0) { hw_read_history(j, h15); hw_set_history(h15); }
            if (hw_detect_page(j, 0, &hw, 1)) { puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1); }
        }
        ok += same(j, hw.ev, hw.nev);
    }
    kv("pages", npg);
    kv("events", ne);
    kv("agree", ok);
    kv("drop", lb ? dl : hw_drop());
    puts_(ok == npg ? "RESULT: PASS\r\n" : "RESULT: FAIL\r\n");
    while (1);
    return 0;
}
