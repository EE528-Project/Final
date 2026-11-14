/* ==========================================================================
 * isp_hw.h  -  HW_ISP driver (P5 T5.4): ISP accelerator (I2) + DMAC (I3)
 * ========================================================================== */
#ifndef ISP_HW_H_
#define ISP_HW_H_

#include "types.h"
#include "isp_defs.h"
#include "isp_sw.h"            /* isp_event_t, ISP_MAX_EV_PAGE, tau_from_sum */

typedef struct {
    int       mode;            /* ISP_MODE_FIXED / ISP_MODE_ADAPTIVE / ISP_MODE_ROBUST */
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

/* one page (I2 4, I3 2): [ADAPTIVE] ARM_STATS + DMA + SUM -> tau, TAU,
 * ARM_DETECT + DMA, pop all events, [last] FLUSH + pop.
 * [ROBUST, 02-algorithm 3.5] ARM_STATS + DMA + BSUM -> LOC tables, ARM_STATS + DMA + LSUM
 * -> c*, tau, LOC_SEL = c*, then as above.
 * flash_page = absolute flash page, j = page index inside the request.
 * Returns 0, or -1 when the DMA or the accelerator does not finish within
 * ISP_HW_TIMEOUT_CYCLES (caller answers ERR HW_TIMEOUT). */
int hw_detect_page(uint32_t flash_page, uint32_t j, hw_ctx_t *c, int last);

/* events dropped since hw_begin (accelerator DROP register) */
uint32_t hw_drop(void);

#endif
