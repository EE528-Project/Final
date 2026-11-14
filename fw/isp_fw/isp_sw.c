/* ==========================================================================
 * isp_sw.c  -  SW_ISP detection (P5 T5.2), SPEC/02-algorithm 2-5, bit-exact
 *
 *   acc[n] = sum_{i=0..15} h[i] * x[n-i]     int32 (|acc| < 2^30, no overflow)
 *   y[n]   = acc[n] >> 15                    arithmetic shift (GCC: floor)
 *   SUM_j  = sum |y[n]| over the page        uint32
 *   tau_j  = tau_from_sum(SUM_j, K)          ADAPTIVE   |  tau   FIXED
 *   ROBUST (V9, 02-algorithm 3.5): block sums -> v9_locations ->
 *            S_c = sum |y - L_c[b]| -> c* = v9_select -> tau_from_sum(S_c*, K),
 *            events on d = y - L_c*[b] (peak = d)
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
#ifndef ISP_SW_NO_ROBUST          /* fw/baseline_sw (MS1, P03 board) builds without V9 */
#include "isp_v9.h"
#endif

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

/* event scan over cnt samples (02-algorithm 4.1, 4.3): v = y[k] - off.
 * Inlined; at the FIXED / ADAPTIVE call off is the constant 0. */
typedef struct {
    int       open;
    uint32_t  pos;
    int32_t   peak;
    uint32_t  nclosed, nev, drop;
} scan_t;

static inline __attribute__((always_inline))
void scan(const int32_t *y, uint32_t n, uint32_t cnt, int32_t off, int32_t tau,
          scan_t *s, isp_event_t *ev)
{
    int      open = s->open;
    uint32_t pos = s->pos;
    int32_t  peak = s->peak;
    uint32_t nclosed = s->nclosed, nev = s->nev, drop = s->drop;
    uint32_t k;

    for (k = 0; k < cnt; k++, n++) {
        int32_t v = y[k] - off;
        if (v > tau) {                                      /* signed compare */
            if (!open) {
                open = 1; pos = n; peak = v;
            } else if (v > peak) {
                pos = n; peak = v;
            }
        } else if (open) {                                  /* closes at n */
            if (nclosed < ISP_FIFO_DEPTH) {
                ev[nev].pos = pos;
                ev[nev].peak = peak;
                nev++;
            } else {
                drop++;                                     /* 02-alg 4.3 */
            }
            nclosed++;
            open = 0;
        }
    }
    s->open = open; s->pos = pos; s->peak = peak;
    s->nclosed = nclosed; s->nev = nev; s->drop = drop;
}

#ifndef ISP_SW_NO_ROBUST
/* ROBUST (V9): candidates from the block sums, residual sums, selection.
 * Returns c*; S[c*] in *sum_sel, the location of c* per block in Lsel. */
static uint32_t robust_choose(const int32_t *y, uint32_t sum0, uint32_t *sum_sel,
                              int32_t *Lsel)
{
    int32_t  B[ISP_V9_NBLK];
    uint32_t S[ISP_V9_NCAND];
    v9_loc_t o;
    uint32_t b, k, cs;

    for (b = 0; b < ISP_V9_NBLK; b++) {                     /* pass 1: block sums */
        const int32_t *p = y + (b << ISP_V9_BLK_LOG2);
        int32_t s = 0;
        for (k = 0; k < (1u << ISP_V9_BLK_LOG2); k++)
            s += p[k];
        B[b] = s;
    }
    v9_locations(B, &o);
    S[0] = sum0;                                            /* L_0 = 0: S_0 = SUM */
    S[1] = S[2] = S[3] = S[4] = 0;                          /* pass 2: residual sums, */
    for (b = 0; b < ISP_V9_NBLK; b++) {                     /* 4 candidates in one sweep */
        const int32_t *p = y + (b << ISP_V9_BLK_LOG2);
        int32_t  l1 = o.page, l2 = o.l4[b >> 2], l3 = o.l2[b >> 1], l4 = o.l1[b];
        uint32_t a1 = 0, a2 = 0, a3 = 0, a4 = 0;
        for (k = 0; k < (1u << ISP_V9_BLK_LOG2); k++) {
            int32_t v = p[k], d1 = v - l1, d2 = v - l2, d3 = v - l3, d4 = v - l4;
            a1 += (uint32_t)(d1 < 0 ? -d1 : d1);
            a2 += (uint32_t)(d2 < 0 ? -d2 : d2);
            a3 += (uint32_t)(d3 < 0 ? -d3 : d3);
            a4 += (uint32_t)(d4 < 0 ? -d4 : d4);
        }
        S[1] += a1; S[2] += a2; S[3] += a3; S[4] += a4;
    }
    cs = v9_select(S);
    *sum_sel = S[cs];
    for (b = 0; b < ISP_V9_NBLK; b++)
        Lsel[b] = v9_loc(&o, cs, b);
    return cs;
}
#endif

void sw_detect_page(const int16_t *x, uint32_t j, sw_ctx_t *c, int last)
{
    const int32_t *y = c->y;
    uint32_t sum = filter_page(x, c->y, c->h);
    uint32_t n = j << ISP_PAGE_SAMPLES_LOG2;               /* n of the first sample */
    int32_t  tau;
    scan_t   s;

    s.open = c->open;
    s.pos = c->pos;
    s.peak = c->peak;
    s.nclosed = 0;
    s.nev = 0;
    s.drop = 0;
    c->cand = 0;
#ifndef ISP_SW_NO_ROBUST
    if (c->mode == ISP_MODE_ROBUST) {
        int32_t  Lsel[ISP_V9_NBLK];
        uint32_t b, ssel;
        c->cand = robust_choose(y, sum, &ssel, Lsel);
        sum = ssel;                                         /* the sum tau comes from */
        tau = (int32_t)tau_from_sum(sum, c->K);
        for (b = 0; b < ISP_V9_NBLK; b++)                   /* pass 3: d = y - L_c*[b] */
            scan(y + (b << ISP_V9_BLK_LOG2), n + (b << ISP_V9_BLK_LOG2),
                 1u << ISP_V9_BLK_LOG2, Lsel[b], tau, &s, c->ev);
    } else
#endif
    {
        tau = (c->mode == ISP_MODE_ADAPTIVE) ? (int32_t)tau_from_sum(sum, c->K) : c->tau;
        scan(y, n, ISP_PAGE_SAMPLES, 0, tau, &s, c->ev);
    }
    if (last && s.open) {                                   /* flush: never dropped */
        c->ev[s.nev].pos = s.pos;
        c->ev[s.nev].peak = s.peak;
        s.nev++;
        s.open = 0;
    }
    c->open = s.open;
    c->pos = s.pos;
    c->peak = s.peak;
    c->sum = sum;
    c->tau_used = (uint32_t)tau;
    c->nev = s.nev;
    c->drop = s.drop;
}

void sw_carry(int16_t *x)
{
    int i;
    for (i = 1; i <= SW_HIST; i++)
        x[-i] = x[ISP_PAGE_SAMPLES - i];
}
