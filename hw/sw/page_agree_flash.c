/* ============================================================================
 * page_agree_flash.c — exact one-page answers on recorded signals (revision round 3, 2026-11-30).
 *
 * Same check as page_agree.c, on data already in the flash (Verilator: tb_soc_console +FLASH=<memh>,
 * built by host/exp2/x24_rtl_pages.py from the evaluation trials; board: written over UART).
 * Flash layout: pages 0 .. N-1 = the trial's samples (N <= 63), page 63 = metadata:
 *   word 0..7  : the 16 filter coefficients, two per word (low half = h[2i])
 *   word 8     : N (pages)
 *   word 9     : K (Q8.8 knob, ROBUST)
 * For every page j: HW one-page request with the history read == page j of the HW whole request
 * (pos, peak). Control: HW one-page request without history, pages that differ.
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
static void kv(const char *k, uint32_t v)
{
    int8_t b[16];
    puts_("PAGEAGREE "); puts_(k); puts_(" = 0x");
    uwrite_int8s(uint32_to_ascii_hex(v, b, 16));
    puts_("\r\n");
}

static int16_t coef[ISP_NTAPS];
static hw_ctx_t hw;
static uint32_t ref_n[MAXPG];
static isp_event_t ref[MAXPG][MAXEV];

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
    uint32_t i, j, e, ne = 0, ok = 0, diff = 0, npg, K;
    int16_t h15[ISP_NTAPS - 1];

    for (i = 0; i < ISP_NTAPS / 2; i++) {
        uint32_t w = FW[META * ISP_PAGE_WORDS + i];
        coef[2 * i] = (int16_t)(w & 0xFFFFu);
        coef[2 * i + 1] = (int16_t)(w >> 16);
    }
    npg = FW[META * ISP_PAGE_WORDS + 8];
    K = FW[META * ISP_PAGE_WORDS + 9];
    if (npg < 1 || npg > MAXPG) { puts_("bad metadata\r\nRESULT: FAIL\r\n"); while (1); }
    hw_set_coef(coef);

    hw_close_pages();
    hw_begin(&hw, ISP_MODE_ROBUST, (uint16_t)K, 0);
    for (j = 0; j < npg; j++) {
        if (hw_detect_page(j, j, &hw, j == npg - 1)) { puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1); }
        ref_n[j] = hw.nev;
        for (e = 0; e < hw.nev; e++) ref[j][e] = hw.ev[e];
        ne += hw.nev;
    }
    for (j = 0; j < npg; j++) {
        hw_close_pages();
        hw_begin(&hw, ISP_MODE_ROBUST, (uint16_t)K, 0);
        if (j > 0) { hw_read_history(j, h15); hw_set_history(h15); }
        if (hw_detect_page(j, 0, &hw, 1)) { puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1); }
        ok += same(j, hw.ev, hw.nev);
        if (j > 0) {
            hw_close_pages();
            hw_begin(&hw, ISP_MODE_ROBUST, (uint16_t)K, 0);
            if (hw_detect_page(j, 0, &hw, 1)) { puts_("HW timeout\r\nRESULT: FAIL\r\n"); while (1); }
            diff += !same(j, hw.ev, hw.nev);
        }
    }
    kv("pages", npg);
    kv("events", ne);
    kv("agree", ok);
    kv("differ_without_history", diff);
    puts_(ok == npg ? "RESULT: PASS\r\n" : "RESULT: FAIL\r\n");
    while (1);
    return 0;
}
