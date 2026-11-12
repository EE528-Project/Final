/* ==========================================================================
 * isp_hw.c  -  HW_ISP driver (P5 T5.4)
 *
 * Register access order (code review checklist, SPEC I2 4 / I3 2 / 03-arch 4):
 *   request : FLASH_CTRL = CLOSE_PAGES (main.c, every exec), CTRL = RESET
 *   page j  : [ADAPTIVE] CTRL = ARM_STATS ; DMA page (LEN, SRC, DST = 0,
 *                        REG0 = EN | PSEL) ; wait DMA BUSY = 0 ; wait DONE ;
 *                        tau = tau_from_sum(SUM, K)
 *             [FIXED]    tau = TAU of the request
 *             TAU = tau ; CTRL = ARM_DETECT ; DMA page ; wait BUSY = 0 ;
 *             wait DONE ; while EVCNT > 0 { EV_POS, EV_PEAK, CTRL = POP }
 *   last    : CTRL = FLUSH ; while EVCNT > 0 { EV_POS, EV_PEAK, CTRL = POP }
 * Every wait gives up after ISP_HW_TIMEOUT_CYCLES (cycle counter).
 * ========================================================================== */
#include "isp_hw.h"
#include "proto.h"             /* REG32, CNT_READ */

#define ACC(off)   REG32(ISP_ADDR_ACCEL + (off))
#define DMA(off)   REG32(ISP_ADDR_DMA + (off))

void hw_set_coef(const int16_t *h)
{
    int i;
    for (i = 0; i < ISP_NTAPS; i++)
        ACC(ISP_ACCEL_COEF0 + 4u * (uint32_t)i) = (uint32_t)(int32_t)h[i];   /* bits[15:0] */
}

void hw_close_pages(void)
{
    DMA(ISP_DMA_FLASH_CTRL) = ISP_DMA_CLOSE_PAGES;
}

void hw_begin(hw_ctx_t *c, int mode, uint16_t K, int32_t tau)
{
    c->mode = mode;
    c->K = K;
    c->tau = tau;
    c->sum = 0;
    c->tau_used = 0;
    c->nev = 0;
    ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_RESET;
}

static int wait_dma_idle(void)
{
    uint32_t t0 = CNT_READ();
    while (DMA(ISP_DMA_REG0) & ISP_DMA_BUSY) {
        if (CNT_READ() - t0 > ISP_HW_TIMEOUT_CYCLES)
            return -1;
    }
    return 0;
}

static int wait_accel_done(void)
{
    uint32_t t0 = CNT_READ();
    while (!(ACC(ISP_ACCEL_STATUS) & ISP_ACCEL_ST_DONE)) {
        if (CNT_READ() - t0 > ISP_HW_TIMEOUT_CYCLES)
            return -1;
    }
    return 0;
}

/* one page from the flash to the accelerator stream (I3 2), then wait */
static int dma_page(uint32_t flash_page)
{
    DMA(ISP_DMA_LEN) = ISP_PAGE_WORDS;
    DMA(ISP_DMA_SRC) = ISP_ADDR_FLASH + flash_page * ISP_PAGE_BYTES;
    DMA(ISP_DMA_DST) = 0;                                   /* accel ignores DST */
    DMA(ISP_DMA_REG0) = ISP_DMA_EN | ISP_DMA_PSEL;
    if (wait_dma_idle())
        return -1;
    return wait_accel_done();                               /* pipeline latency */
}

static void pop_all(hw_ctx_t *c)
{
    while (ACC(ISP_ACCEL_EVCNT) != 0) {
        uint32_t pos  = ACC(ISP_ACCEL_EV_POS);
        int32_t  peak = (int32_t)ACC(ISP_ACCEL_EV_PEAK);
        ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_POP;
        if (c->nev < ISP_MAX_EV_PAGE) {                     /* never more by design */
            c->ev[c->nev].pos = pos;
            c->ev[c->nev].peak = peak;
            c->nev++;
        }
    }
}

int hw_detect_page(uint32_t flash_page, uint32_t j, hw_ctx_t *c, int last)
{
    uint32_t tau;
    (void)j;                                   /* pos counts from the request start in HW */
    c->nev = 0;
    c->sum = 0;
    if (c->mode == ISP_MODE_ADAPTIVE) {
        ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_ARM_STATS;     /* pass 1: statistics */
        if (dma_page(flash_page))
            return -1;
        c->sum = ACC(ISP_ACCEL_SUM);
        tau = tau_from_sum(c->sum, c->K);
    } else {
        tau = (uint32_t)c->tau;
    }
    c->tau_used = tau;
    ACC(ISP_ACCEL_TAU) = tau;                               /* every page, both modes */
    ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_ARM_DETECT;        /* pass 2: detection */
    if (dma_page(flash_page))                               /* page register: no tR */
        return -1;
    pop_all(c);
    if (last) {
        ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_FLUSH;
        pop_all(c);
    }
    return 0;
}

uint32_t hw_drop(void)
{
    return ACC(ISP_ACCEL_DROP);
}
