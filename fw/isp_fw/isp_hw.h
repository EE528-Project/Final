/* ==========================================================================
 * isp_hw.h  -  HW_ISP driver (P5 T5.4): ISP accelerator (I2) + DMAC (I3)
 * ========================================================================== */
#ifndef ISP_HW_H_
#define ISP_HW_H_

#include "types.h"
#include "isp_defs.h"
#include "isp_sw.h"            /* isp_event_t, ISP_MAX_EV_PAGE, tau_from_sum */

typedef struct {
    int       mode;            /* ISP_MODE_FIXED / ADAPTIVE / ROBUST / RUNNING (v3: tau = sb | ss << 8 | L << 12) */
    int       keep;            /* RUNNING lookback (02-algorithm 3.6.1): 1 = RM_CTL.KEEP, DETECT pass only */
    uint32_t  multi_ctl;       /* staggered lookback (3.6.2): RM_CTL MULTI | LOAD | OUT bits for this page, else 0 */
    int       rev;             /* RUNNING backward-pass start (3.6.3): a backward REPLAY_DETECT before detection */
    uint16_t  K;
    int32_t   tau;
    /* results of the last page */
    uint32_t  sum;             /* pass-1 SUM (ADAPTIVE), LSUM[c*] (ROBUST), else 0 */
    uint32_t  cand;            /* ROBUST: chosen location candidate c*, else 0 */
    uint32_t  tau_used;
    uint32_t  nev;
    isp_event_t ev[ISP_MAX_EV_PAGE];
} hw_ctx_t;

/* SETCOEF: COEF[i] = h[i] (I2 1). Kept by the accelerator across RESET. */
void hw_set_coef(const int16_t *h);

/* FLASH_CTRL.CLOSE_PAGES (I3), used at the start of every DETECT */
void hw_close_pages(void);

/* start of an HW_ISP request: CTRL = RESET (filter history, FIFO, DROP = 0) */
void hw_begin(hw_ctx_t *c, int mode, uint16_t K, int32_t tau);

/* v3: after hw_begin, start the filter from the samples before the request (exact one-page answers).
 * hist[k] = x[start - 1 - k], k = 0 .. ISP_NTAPS - 2 (hist[0] = latest sample); written to ACCEL_HIST (I2). */
void hw_set_history(const int16_t *hist);

/* v3: hist[] for a request starting at flash page `page` (> 0): the last ISP_NTAPS - 1 samples of page - 1
 * read from the flash (the read model's H read). */
void hw_read_history(uint32_t page, int16_t *hist);

/* one page (I2 4, I3 2): [ADAPTIVE] ARM_STATS + DMA + SUM -> tau, TAU,
 * ARM_DETECT + DMA, pop all events, [last] FLUSH + pop.
 * [ROBUST, 02-algorithm 3.5] ARM_STATS + DMA + BSUM -> LOC tables, ARM_STATS + DMA + LSUM
 * -> c*, tau, LOC_SEL = c*, then as above.
 * flash_page = absolute flash page, j = page index inside the request.
 * Returns 0, or -1 when the DMA or the accelerator does not finish within
 * ISP_HW_TIMEOUT_CYCLES (caller answers ERR HW_TIMEOUT). */
int hw_detect_page(uint32_t flash_page, uint32_t j, hw_ctx_t *c, int last);

/* v3 RUNNING lookback (02-algorithm 3.6.1, I2 4), L = tau bits [15:12] > 0: the answer for flash page a (index j
 * in the request) from a run that starts at s = max(0, a - L): CTRL = RESET, [hist, s > 0] filter history of s,
 * page s as RUNNING (page statistics), pages s + 1 .. a with RM_CTL.KEEP (DETECT pass only, from the flash).
 * Events of pages s .. a - 1 are discarded; c->ev holds page a's events with pos rebased to j * PAGE_SAMPLES;
 * *drop += page a's drops. Returns 0 or -1 (timeout). */
int hw_detect_page_lookback(uint32_t a, uint32_t j, hw_ctx_t *c, int hist, uint32_t *drop);

/* v3 staggered lookback (02-algorithm 3.6.2): a contiguous request [start, start + npages) with the history flag and
 * L = tau bits [15:12] <= ISP_RM_SLOTS - 1, one run from s = max(0, start - L): every page gets its statistics passes
 * and one DETECT pass (one flash read); slot (k - s) mod ISP_RM_SLOTS starts at page k and the slot that started at
 * max(s, k - L) answers page k. Pages before start are processed, their events and drops discarded; emit(j, c) is
 * called for every requested page j with pos rebased to j * PAGE_SAMPLES. *drop += requested pages' drops. */
int hw_detect_range_staggered(uint32_t start, uint32_t npages, hw_ctx_t *c, uint32_t *drop,
                              void (*emit)(uint32_t j, const hw_ctx_t *c));
int hw_detect_range_stagger(uint32_t start, uint32_t npages, hw_ctx_t *c, uint32_t st, uint32_t *drop,
                            void (*emit)(uint32_t j, const hw_ctx_t *c));   /* 3.6.4 */

/* events dropped since hw_begin (accelerator DROP register) */
uint32_t hw_drop(void);

#endif
