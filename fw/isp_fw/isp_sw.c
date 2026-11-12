/* ==========================================================================
 * isp_sw.c  -  SW_ISP detection (P5 T5.2), SPEC/02-algorithm 2-5, bit-exact
 *
 *   acc[n] = sum_{i=0..15} h[i] * x[n-i]     int32 (|acc| < 2^30, no overflow)
 *   y[n]   = acc[n] >> 15                    arithmetic shift (GCC: floor)
 *   SUM_j  = sum |y[n]| over the page        uint32
 *   tau_j  = tau_from_sum(SUM_j, K)          ADAPTIVE   |  tau   FIXED
 *   event  : y > tau_j opens / updates (pos = first max), y <= tau_j closes
 *   page limit FIFO_DEPTH closed events, extra ones counted as drop;
 *   the flush event of the last page is never dropped.
 *
 * The y buffer is filled once per page and used for SUM and for detection
 * (03-architecture 5: "page one y buffer, reuse").
 * No division, no floating point (the P03 core has neither a divider nor
 * a use for the FPU here).
 * ========================================================================== */
#include "isp_sw.h"

uint32_t tau_from_sum(uint32_t sum, uint16_t K)
{
    uint32_t m = sum >> ISP_PAGE_SAMPLES_LOG2;             /* mean |y| (floor) */
    return ((uint32_t)K * m) >> ISP_K_FRAC_BITS;           /* (K * m) >> 8     */
}

void sw_begin(sw_ctx_t *c, const int16_t *h, int mode, uint16_t K, int32_t tau,
              int32_t *ybuf, int16_t *xbuf)
{
    int i;
    c->h = h;
    c->mode = mode;
    c->K = K;
    c->tau = tau;
    c->y = ybuf;
    c->open = 0;
    c->pos = 0;
    c->peak = 0;
    c->sum = 0;
    c->tau_used = 0;
    c->nev = 0;
    c->drop = 0;
    for (i = 0; i < SW_XPAD; i++)          /* x[n] = 0 for n < 0 (02-alg 2) */
        xbuf[i] = 0;
}

/* y[k] for the page and SUM. x[-15..-1] = history (see isp_sw.h). */
static uint32_t filter_page(const int16_t *x, int32_t *y, const int16_t *h)
{
    int32_t hh[ISP_NTAPS];
    uint32_t sum = 0;
    uint32_t k;
    int i;

    for (i = 0; i < ISP_NTAPS; i++)
        hh[i] = h[i];

    for (k = 0; k < ISP_PAGE_SAMPLES; k++) {
        const int16_t *p = x + k;
        int32_t acc = 0;
#pragma GCC unroll 16
        for (i = 0; i < ISP_NTAPS; i++)
            acc += hh[i] * (int32_t)p[-i];
        int32_t v = acc >> 15;                              /* 02-alg 2 */
        y[k] = v;
        sum += (uint32_t)(v < 0 ? -v : v);
    }
    return sum;
}

void sw_detect_page(const int16_t *x, uint32_t j, sw_ctx_t *c, int last)
{
    const int32_t *y = c->y;
    uint32_t sum = filter_page(x, c->y, c->h);
    int32_t  tau = (c->mode == ISP_MODE_ADAPTIVE) ? (int32_t)tau_from_sum(sum, c->K)
                                                   : c->tau;
    uint32_t n = j << ISP_PAGE_SAMPLES_LOG2;               /* n of the first sample */
    int      open = c->open;
    uint32_t pos = c->pos;
    int32_t  peak = c->peak;
    uint32_t nclosed = 0, nev = 0, drop = 0;
    uint32_t k;

    for (k = 0; k < ISP_PAGE_SAMPLES; k++, n++) {
        int32_t v = y[k];
        if (v > tau) {                                      /* signed compare */
            if (!open) {
                open = 1; pos = n; peak = v;
            } else if (v > peak) {
                pos = n; peak = v;
            }
        } else if (open) {                                  /* closes at n */
            if (nclosed < ISP_FIFO_DEPTH) {
                c->ev[nev].pos = pos;
                c->ev[nev].peak = peak;
                nev++;
            } else {
                drop++;                                     /* 02-alg 4.3 */
            }
            nclosed++;
            open = 0;
        }
    }
    if (last && open) {                                     /* flush: never dropped */
        c->ev[nev].pos = pos;
        c->ev[nev].peak = peak;
        nev++;
        open = 0;
    }
    c->open = open;
    c->pos = pos;
    c->peak = peak;
    c->sum = sum;
    c->tau_used = (uint32_t)tau;
    c->nev = nev;
    c->drop = drop;
}

void sw_carry(int16_t *x)
{
    int i;
    for (i = 1; i <= SW_HIST; i++)
        x[-i] = x[ISP_PAGE_SAMPLES - i];
}
