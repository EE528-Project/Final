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
 *   ROBUST (V9, 02-algorithm 3.5, I2 4), page j:
 *             CTRL = ARM_STATS ; DMA page ; wait ; read BSUM[0..15]
 *             v9_locations -> LOC_IDX = 0 ; 64 x LOC_DATA (L_1..L_4, 16 each)
 *             CTRL = ARM_STATS ; DMA page ; wait ; read LSUM[0..4]
 *             c* = v9_select ; tau = tau_from_sum(LSUM[c*], K) ; LOC_SEL = c*
 *             TAU = tau ; CTRL = ARM_DETECT ; ... (as above)
 *             The page stays open in the flash: only pass 1 pays tR.
 *             RESET (hw_begin) sets LOC_SEL = 0, so FIXED / ADAPTIVE never touch
 *             the new registers and behave exactly as before.
 *   RUNNING (v3, 02-algorithm 3.6, I2 4), page j:
 *             CTRL = ARM_STATS ; DMA page ; wait ; Sy = sum BSUM[0..15] ; m = Sy >> 11
 *             LOC_IDX = 0 ; 16 x LOC_DATA = m (L_1) ; REPLAY_STATS ; S1 = LSUM[1]
 *             RM_B0 = Sy << 5 ; RM_S0 = S1 << 5 ; RM_K = K ; RM_CTL = EN | sb, ss (tau field)
 *             REPLAY_DETECT ; ... (as above). RESET clears RM_CTL, so the other modes
 *             never see RUNNING.
 * Every wait gives up after ISP_HW_TIMEOUT_CYCLES (cycle counter).
 * ========================================================================== */
#include "isp_hw.h"
#include "isp_v9.h"
#include "proto.h"             /* REG32, CNT_READ */

#define ACC(off)   REG32(ISP_ADDR_ACCEL + (off))
#define DMA(off)   REG32(ISP_ADDR_DMA + (off))

void hw_set_coef(const int16_t *h)
{
    int i;
    for (i = 0; i < ISP_NTAPS; i++)
        ACC(ISP_ACCEL_COEF0 + 4u * (uint32_t)i) = (uint32_t)(int32_t)h[i];   /* bits[15:0] */
}

void hw_set_history(const int16_t *hist)
{
    uint32_t i;
    for (i = 0; i < ISP_ACCEL_HIST_WORDS; i++) {
        uint32_t lo = (uint16_t)hist[2 * i];
        uint32_t hi = (2 * i + 1 < ISP_NTAPS - 1) ? (uint16_t)hist[2 * i + 1] : 0u;
        ACC(ISP_ACCEL_HIST0 + 4u * i) = lo | (hi << 16);
    }
}

void hw_read_history(uint32_t page, int16_t *hist)
{
    volatile uint32_t *prev = (volatile uint32_t *)ISP_ADDR_FLASH + (page - 1u) * ISP_PAGE_WORDS;   /* page > 0 */
    uint32_t k;
    for (k = 0; k < ISP_NTAPS - 1; k++) {                   /* hist[k] = sample P - 1 - k of page - 1 */
        uint32_t n = ISP_PAGE_SAMPLES - 1 - k;
        uint32_t w = prev[n >> 1];
        hist[k] = (int16_t)((n & 1u) ? (w >> 16) : (w & 0xFFFFu));   /* I7: low half = earlier sample */
    }
}

void hw_close_pages(void)
{
    DMA(ISP_DMA_FLASH_CTRL) = ISP_DMA_CLOSE_PAGES;
}

void hw_begin(hw_ctx_t *c, int mode, uint16_t K, int32_t tau)
{
    c->mode = mode;
    c->keep = 0;
    c->multi_ctl = 0;
    c->rev = (mode == ISP_MODE_RUNNING) && (((uint32_t)tau & ISP_RM_TAU_REV) != 0u);
    c->K = K;
    c->tau = tau;
    c->sum = 0;
    c->tau_used = 0;
    c->cand = 0;
    c->nev = 0;
    ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_RESET;
}

#ifdef ISP_HW_PROFILE                  /* bench builds only: cycles the core spends polling */
uint32_t hw_wait_cycles;
#define PROF_ADD(t0) (hw_wait_cycles += CNT_READ() - (t0))
#else
#define PROF_ADD(t0) ((void)(t0))
#endif

static int wait_dma_idle(void)
{
    uint32_t t0 = CNT_READ();
    while (DMA(ISP_DMA_REG0) & ISP_DMA_BUSY) {
        if (CNT_READ() - t0 > ISP_HW_TIMEOUT_CYCLES)
            return -1;
    }
    PROF_ADD(t0);
    return 0;
}

static int wait_accel_done(void)
{
    uint32_t t0 = CNT_READ();
    while (!(ACC(ISP_ACCEL_STATUS) & ISP_ACCEL_ST_DONE)) {
        if (CNT_READ() - t0 > ISP_HW_TIMEOUT_CYCLES)
            return -1;
    }
    PROF_ADD(t0);
    return 0;
}

/* v3 (ISP_PAGE_BUFFER): a later pass of the same page replays the accelerator's page
   buffer instead of reading the flash again. cmd = the pass's ARM command. */
static int pass_again(uint32_t flash_page, uint32_t cmd);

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

static int pass_again(uint32_t flash_page, uint32_t cmd)
{
#if ISP_PAGE_BUFFER
    (void)flash_page;
    ACC(ISP_ACCEL_CTRL) = (cmd == ISP_ACCEL_CTRL_ARM_STATS) ? ISP_ACCEL_CTRL_REPLAY_STATS
                                                            : ISP_ACCEL_CTRL_REPLAY_DETECT;
    return wait_accel_done();
#else
    ACC(ISP_ACCEL_CTRL) = cmd;
    return dma_page(flash_page);                            /* page register: no tR */
#endif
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

/* ROBUST (V9) passes 1 and 2: returns 0 and sets c->sum = S_c*, c->cand = c* */
static int robust_passes(uint32_t flash_page, hw_ctx_t *c)
{
    int32_t  B[ISP_V9_NBLK];
    uint32_t S[ISP_V9_NCAND];
    v9_loc_t o;
    uint32_t b, k;

    ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_ARM_STATS;         /* pass 1: block sums */
    if (dma_page(flash_page))
        return -1;
    for (b = 0; b < ISP_V9_NBLK; b++)
        B[b] = (int32_t)ACC(ISP_ACCEL_BSUM0 + 4u * b);
    v9_locations(B, &o);
    ACC(ISP_ACCEL_LOC_IDX) = 0;                             /* L_1 .. L_4 (L_0 = 0 in HW) */
    for (b = 0; b < ISP_V9_NBLK; b++)
        ACC(ISP_ACCEL_LOC_DATA) = (uint32_t)o.page;
    for (b = 0; b < ISP_V9_NBLK; b++)
        ACC(ISP_ACCEL_LOC_DATA) = (uint32_t)o.l4[b >> 2];
    for (b = 0; b < ISP_V9_NBLK; b++)
        ACC(ISP_ACCEL_LOC_DATA) = (uint32_t)o.l2[b >> 1];
    for (b = 0; b < ISP_V9_NBLK; b++)
        ACC(ISP_ACCEL_LOC_DATA) = (uint32_t)o.l1[b];
    if (pass_again(flash_page, ISP_ACCEL_CTRL_ARM_STATS))  /* pass 2: residual sums */
        return -1;
    for (k = 0; k < ISP_V9_NCAND; k++)
        S[k] = ACC(ISP_ACCEL_LSUM0 + 4u * k);
    c->cand = v9_select(S);
    c->sum = S[c->cand];
    ACC(ISP_ACCEL_LOC_SEL) = c->cand;
    return 0;
}

/* RUNNING (v3, 02-algorithm 3.6) passes 1 and 2: page sum, |y - m| sum, then the RM_* registers */
static int running_passes(uint32_t flash_page, hw_ctx_t *c)
{
    int32_t  sy = 0, m;
    uint32_t s1, b, ctl;
    const uint32_t sh = ISP_RM_FRAC_BITS - ISP_PAGE_SAMPLES_LOG2;

    ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_ARM_STATS;         /* pass 1: block sums */
    if (dma_page(flash_page))
        return -1;
    for (b = 0; b < ISP_V9_NBLK; b++)
        sy += (int32_t)ACC(ISP_ACCEL_BSUM0 + 4u * b);
    m = sy >> ISP_PAGE_SAMPLES_LOG2;                        /* arithmetic (floor), as 02-algorithm 2 */
    ACC(ISP_ACCEL_LOC_IDX) = 0;                             /* L_1[b] = m (c = 1) */
    for (b = 0; b < ISP_V9_NBLK; b++)
        ACC(ISP_ACCEL_LOC_DATA) = (uint32_t)m;
    if (pass_again(flash_page, ISP_ACCEL_CTRL_ARM_STATS))  /* pass 2: sum |y - m| */
        return -1;
    s1 = ACC(ISP_ACCEL_LSUM0 + 4u);
    c->sum = s1;
    ctl = ISP_ACCEL_RM_EN | (((uint32_t)c->tau & ISP_RM_SHIFT_MAX) << ISP_ACCEL_RM_SB_LSB)
                          | ((((uint32_t)c->tau >> ISP_RM_TAU_SS_LSB) & ISP_RM_SHIFT_MAX) << ISP_ACCEL_RM_SS_LSB);
    ACC(ISP_ACCEL_RM_B0) = (uint32_t)sy << sh;              /* page mean, Q.16 (|Sy| < 2^26) */
    ACC(ISP_ACCEL_RM_S0) = s1 << sh;                        /* mean |y - m|, Q.16 (S1 < 2^27) */
    ACC(ISP_ACCEL_RM_K) = c->K;
    ACC(ISP_ACCEL_RM_CTL) = ctl | c->multi_ctl;            /* 3.6.2: MULTI | LOAD | OUT, else 0 */
    return 0;
}

/* 02-algorithm 3.6.3: after the statistics passes, one backward REPLAY_DETECT (RM_CTL.REV: page buffer read from the
   end, filter history 0, no events, nothing committed) leaves Bm, Sd at the start values; detection keeps them */
static int rev_pass(uint32_t flash_page, hw_ctx_t *c)
{
    const uint32_t f = (((uint32_t)c->tau & ISP_RM_SHIFT_MAX) << ISP_ACCEL_RM_SB_LSB)
                     | ((((uint32_t)c->tau >> ISP_RM_TAU_SS_LSB) & ISP_RM_SHIFT_MAX) << ISP_ACCEL_RM_SS_LSB);
    ACC(ISP_ACCEL_RM_CTL) = ISP_ACCEL_RM_EN | ISP_ACCEL_RM_REV | f;
    ACC(ISP_ACCEL_TAU) = 0;
    if (pass_again(flash_page, ISP_ACCEL_CTRL_ARM_DETECT))
        return -1;
    ACC(ISP_ACCEL_RM_CTL) = ISP_ACCEL_RM_EN | ISP_ACCEL_RM_KEEP | f;
    return 0;
}

int hw_detect_page(uint32_t flash_page, uint32_t j, hw_ctx_t *c, int last)
{
    uint32_t tau;
    (void)j;                                   /* pos counts from the request start in HW */
    c->nev = 0;
    c->sum = 0;
    c->cand = 0;
    if (c->mode == ISP_MODE_ROBUST) {
        if (robust_passes(flash_page, c))
            return -1;
        tau = tau_from_sum(c->sum, c->K);
    } else if (c->mode == ISP_MODE_RUNNING && c->keep) {   /* v3 lookback (3.6.1): Bm, Sd carry on */
        ACC(ISP_ACCEL_RM_CTL) = ISP_ACCEL_RM_EN | ISP_ACCEL_RM_KEEP
                              | (((uint32_t)c->tau & ISP_RM_SHIFT_MAX) << ISP_ACCEL_RM_SB_LSB)
                              | ((((uint32_t)c->tau >> ISP_RM_TAU_SS_LSB) & ISP_RM_SHIFT_MAX) << ISP_ACCEL_RM_SS_LSB);
        tau = 0;
    } else if (c->mode == ISP_MODE_RUNNING) {
        if (running_passes(flash_page, c))
            return -1;
        if (c->rev && rev_pass(flash_page, c))              /* 3.6.3: backward pass, then RM_CTL.KEEP */
            return -1;
        tau = 0;                                            /* not used: RM_CTL.EN gives tau[n] */
    } else if (c->mode == ISP_MODE_ADAPTIVE) {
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
    if (c->mode == ISP_MODE_FIXED || c->keep) {             /* single pass: from the flash */
        ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_ARM_DETECT;
        if (dma_page(flash_page))
            return -1;
    } else if (pass_again(flash_page, ISP_ACCEL_CTRL_ARM_DETECT))   /* detection */
        return -1;
    pop_all(c);
    if (last || ISP_PAGE_SCOPED_EVENTS) {                   /* page-scoped events: flush every page */
        ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_FLUSH;
        pop_all(c);
    }
    return 0;
}

int hw_detect_page_lookback(uint32_t a, uint32_t j, hw_ctx_t *c, int hist, uint32_t *drop)
{
    const uint32_t L = ((uint32_t)c->tau >> ISP_RM_TAU_L_LSB) & ISP_RM_L_MAX;
    const uint32_t s = (a > L) ? a - L : 0u;
    uint32_t k, i, d0 = 0;
    ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_RESET;             /* new run: state, positions, history, DROP */
    if (hist && s > 0) {
        int16_t h15[ISP_NTAPS - 1];
        hw_read_history(s, h15);
        hw_set_history(h15);
    }
    for (k = s; k <= a; k++) {
        c->keep = (k > s);
        if (k == a)
            d0 = ACC(ISP_ACCEL_DROP);
        if (hw_detect_page(k, k - s, c, k == a))            /* events of pages < a are popped and dropped */
            return -1;
    }
    c->keep = 0;
    *drop += ACC(ISP_ACCEL_DROP) - d0;
    for (i = 0; i < c->nev; i++)                            /* HW pos counts from page s */
        c->ev[i].pos = c->ev[i].pos - (a - s) * ISP_PAGE_SAMPLES + j * ISP_PAGE_SAMPLES;
    return 0;
}

int hw_detect_range_staggered(uint32_t start, uint32_t npages, hw_ctx_t *c, uint32_t *drop,
                              void (*emit)(uint32_t j, const hw_ctx_t *c))
{
    const uint32_t L = ((uint32_t)c->tau >> ISP_RM_TAU_L_LSB) & ISP_RM_L_MAX;
    const uint32_t s = (start > L) ? start - L : 0u;
    const uint32_t end = start + npages;
    uint32_t k, i, d0, ld = 0, out;                         /* ld = (k - s) mod ISP_RM_SLOTS (no divider) */
    ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_RESET;             /* one run for the whole request */
    if (s > 0) {
        int16_t h15[ISP_NTAPS - 1];
        hw_read_history(s, h15);
        hw_set_history(h15);
    }
    for (k = s; k < end; k++) {
        out = (k >= s + L) ? ((ld >= L) ? ld - L : ld + ISP_RM_SLOTS - L) : 0u;   /* slot of page max(s, k - L) */
        c->multi_ctl = ISP_ACCEL_RM_MULTI | (ld << ISP_ACCEL_RM_LOAD_LSB) | (out << ISP_ACCEL_RM_OUT_LSB);
        d0 = ACC(ISP_ACCEL_DROP);
        if (hw_detect_page(k, k - s, c, k == end - 1)) {
            c->multi_ctl = 0;
            return -1;
        }
        if (k >= start) {
            *drop += ACC(ISP_ACCEL_DROP) - d0;
            for (i = 0; i < c->nev; i++)                     /* HW pos counts from page s */
                c->ev[i].pos = c->ev[i].pos - (k - s) * ISP_PAGE_SAMPLES + (k - start) * ISP_PAGE_SAMPLES;
            emit(k - start, c);
        }
        ld = (ld + 1u == ISP_RM_SLOTS) ? 0u : ld + 1u;
    }
    c->multi_ctl = 0;
    return 0;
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

/* 02-algorithm 3.6.4 (v4, 2026-12-01): programmable stagger. Slots start at log pages that are multiples of st (a fixed
   function of the page number, so the answer does not depend on the request's shape); page k's answer comes from the
   slot started at c(k) = st * floor((k - L) / st), warm-up L .. L + st - 1. Needs (ISP_RM_SLOTS - 1) * st >= L. Pages that
   start no slot use RM_CTL LOAD = ISP_RM_SLOTS (no-load). */
int hw_detect_range_stagger(uint32_t start, uint32_t npages, hw_ctx_t *c, uint32_t st, uint32_t *drop,
                            void (*emit)(uint32_t j, const hw_ctx_t *c))
{
    const uint32_t L = ((uint32_t)c->tau >> ISP_RM_TAU_L_LSB) & ISP_RM_L_MAX;
    const uint32_t end = start + npages;
    uint32_t c0, k, i, d0, ld, ck, out, r;
    if (st == 0u || (ISP_RM_SLOTS - 1u) * st < L)
        return -1;
    c0 = (start >= L) ? st * udiv_(start - L, st, 0) : 0u;
    ACC(ISP_ACCEL_CTRL) = ISP_ACCEL_CTRL_RESET;             /* one run for the whole request */
    if (c0 > 0) {
        int16_t h15[ISP_NTAPS - 1];
        hw_read_history(c0, h15);
        hw_set_history(h15);
    }
    for (k = c0; k < end; k++) {
        { uint32_t q = udiv_(k, st, &r); udiv_(q, ISP_RM_SLOTS, &ld); if (r != 0u) ld = ISP_RM_SLOTS; }   /* no-load between start pages */
        ck = (k >= L) ? st * udiv_(k - L, st, 0) : 0u;
        if (ck < c0)
            ck = c0;                                                          /* warm-up pages: output dropped */
        udiv_(udiv_(ck, st, 0), ISP_RM_SLOTS, &out);
        c->multi_ctl = ISP_ACCEL_RM_MULTI | (ld << ISP_ACCEL_RM_LOAD_LSB) | (out << ISP_ACCEL_RM_OUT_LSB);
        d0 = ACC(ISP_ACCEL_DROP);
        if (hw_detect_page(k, k - c0, c, k == end - 1)) {
            c->multi_ctl = 0;
            return -1;
        }
        if (k >= start) {
            *drop += ACC(ISP_ACCEL_DROP) - d0;
            for (i = 0; i < c->nev; i++)                     /* HW pos counts from page c0 */
                c->ev[i].pos = c->ev[i].pos - (k - c0) * ISP_PAGE_SAMPLES + (k - start) * ISP_PAGE_SAMPLES;
            emit(k - start, c);
        }
    }
    c->multi_ctl = 0;
    return 0;
}

uint32_t hw_drop(void)
{
    return ACC(ISP_ACCEL_DROP);
}
