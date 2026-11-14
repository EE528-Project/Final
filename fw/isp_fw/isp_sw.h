/* ==========================================================================
 * isp_sw.h  -  SW_ISP detection (P5 T5.2), bit-exact with SPEC/02-algorithm.
 *
 * Also builds on a PC (gcc -DISP_HOST_TEST) for fw/isp_fw/test_host.
 *
 * Sample buffer layout used by sw_detect_page (x = buf + SW_XPAD):
 *     x[-15] .. x[-1]   previous 15 samples (0 at request start, 02-alg 2)
 *     x[0]  .. x[2047]  the PAGE_SAMPLES samples of request page j
 * SW_XPAD = 16 keeps x 4-byte aligned, so a page can be copied from the
 * flash one 32-bit word (= 2 samples, I7) at a time.
 * ========================================================================== */
#ifndef ISP_SW_H_
#define ISP_SW_H_

#ifdef ISP_HOST_TEST
#include <stdint.h>
#else
#include "types.h"
#endif
#include "isp_defs.h"

#define SW_HIST    (ISP_NTAPS - 1)            /* history samples carried between pages */
#define SW_XPAD    (ISP_NTAPS)                /* slots in front of the page in the buffer */
#define SW_BUF_LEN (SW_XPAD + ISP_PAGE_SAMPLES)
#define ISP_MAX_EV_PAGE (ISP_FIFO_DEPTH + 1)   /* reported per page: limit + flush event */

/* event record (I7 4): pos u32, peak i32 */
typedef struct {
    uint32_t pos;
    int32_t  peak;
} isp_event_t;

typedef struct {
    /* request settings */
    const int16_t *h;          /* h[0..NTAPS-1] (Q1.15) */
    int       mode;            /* ISP_MODE_FIXED, ISP_MODE_ADAPTIVE or ISP_MODE_ROBUST */
    uint16_t  K;               /* ADAPTIVE dial, Q8.8 */
    int32_t   tau;             /* FIXED threshold */
    int32_t  *y;               /* work buffer, PAGE_SAMPLES entries */
    /* event state carried across pages (02-algorithm 4.1) */
    int       open;
    uint32_t  pos;
    int32_t   peak;
    /* results of the last page */
    uint32_t  sum;             /* SUM_j = sum |y| over the page (ROBUST: S_c*) */
    uint32_t  cand;            /* ROBUST: chosen location candidate c* (0..4), else 0 */
    uint32_t  tau_used;        /* tau_j */
    uint32_t  nev;             /* events reported for the page (incl. flush) */
    uint32_t  drop;            /* events dropped by the page limit (02-alg 4.3) */
    isp_event_t ev[ISP_MAX_EV_PAGE];
} sw_ctx_t;

/* 02-algorithm 3.3. Shared by SW_ISP and HW_ISP (P5: one function). */
uint32_t tau_from_sum(uint32_t sum, uint16_t K);

/* start of a request: settings, event state cleared, filter history = 0 */
void sw_begin(sw_ctx_t *c, const int16_t *h, int mode, uint16_t K, int32_t tau,
              int32_t *ybuf, int16_t *xbuf);

/* one page (02-algorithm 5): y over the page, SUM, tau, events with the
 * page limit, and the flush when last != 0. Results in c->ev / nev / drop.
 * ROBUST (V9, 02-algorithm 3.5): location candidates, S_c, c*, tau from S_c*, events on y - L_c*. */
void sw_detect_page(const int16_t *x, uint32_t j, sw_ctx_t *c, int last);

/* after a page: keep its last 15 samples as the history of the next page */
void sw_carry(int16_t *x);

#endif
