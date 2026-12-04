/* ==========================================================================
 * main.c  -  Team 16 In-Storage Detection firmware (P5): command loop,
 *            DETECT dispatch (HOST / SW_ISP / HW_ISP), END (T5.1 - T5.5)
 *
 * SPEC: interfaces/I1 (protocol, error order = host/tests/fake_device.py),
 *       I2 / I3 (HW_ISP driver in isp_hw.c), I6 (flash AHB), 02-algorithm,
 *       03-architecture 4 / 5.
 *
 * Memory (64 KB main memory, P5): proto_rx 4.1 KB, sample page 4 KB,
 * y page 8 KB, events 0.5 KB, code ~ 10 KB, stack at the top.
 * Large data lives only in the flash.
 * ========================================================================== */
#include "types.h"
#include "isp_defs.h"
#include "proto.h"
#include "isp_sw.h"
#include "isp_hw.h"

#define FLASH_W   ((volatile uint32_t *)ISP_ADDR_FLASH)    /* flash as 32-bit words */

/* --------------------------------------------------------------- buffers */
static int16_t  coef[ISP_NTAPS];
static int      coef_valid;                 /* 0 until the first SETCOEF (I1 2) */

static uint32_t page_words[SW_BUF_LEN / 2]; /* SW_XPAD history + one page (int16) */
static int32_t  ybuf[ISP_PAGE_SAMPLES];
static sw_ctx_t sw;
static hw_ctx_t hw;

/* GCC may call these for struct copies / clears even with -ffreestanding */
void *memset(void *d, int c, size_t n)
{
    uint8_t *p = (uint8_t *)d;
    while (n--) *p++ = (uint8_t)c;
    return d;
}
void *memcpy(void *d, const void *s, size_t n)
{
    uint8_t *p = (uint8_t *)d;
    const uint8_t *q = (const uint8_t *)s;
    while (n--) *p++ = *q++;
    return d;
}

/* --------------------------------------------------------------- helpers */
/* flash range rule of WRITE / READ (I1 2) */
static int range_ok(uint32_t offset, uint32_t nbytes)
{
    return (offset & 3u) == 0 && (nbytes & 3u) == 0 &&
           nbytes >= 1 && nbytes <= ISP_RW_MAX_BYTES &&
           offset < ISP_FLASH_BYTES && nbytes <= ISP_FLASH_BYTES - offset;
}

/* one page from the flash into dst (1024 word loads through AHB, I6).
 * The first load of a new page waits tR (HREADYOUT = 0, the core stalls). */
static void read_page(uint32_t flash_page, uint32_t *dst)
{
    volatile uint32_t *src = FLASH_W + flash_page * ISP_PAGE_WORDS;
    uint32_t i;
    for (i = 0; i < ISP_PAGE_WORDS; i++)
        dst[i] = src[i];
}

static void send_events(uint32_t j, const isp_event_t *ev, uint32_t n)
{
    uint32_t i;
    frame_begin(ISP_TYPE_EVENTS, (uint16_t)(4 + n * ISP_EVENT_BYTES));
    frame_u16((uint16_t)j);
    frame_u16((uint16_t)n);
    for (i = 0; i < n; i++) {
        frame_u32(ev[i].pos);
        frame_u32((uint32_t)ev[i].peak);
    }
    frame_end();
}

/* --------------------------------------------------------------- requests */
static void cmd_ping(uint16_t len)
{
    if (len != 0) { send_err(ISP_ERR_BAD_LEN, ISP_OP_PING); return; }
    send_ack_u32(ISP_PROTO_VERSION);
}

static void cmd_write(const uint8_t *p, uint16_t len)
{
    uint32_t offset, nbytes, i;
    volatile uint32_t *dst;
    if (len < 8 || ((len - 4) & 3u)) { send_err(ISP_ERR_BAD_LEN, ISP_OP_WRITE); return; }
    offset = rd32(p);
    nbytes = (uint32_t)len - 4;
    if (!range_ok(offset, nbytes)) { send_err(ISP_ERR_BAD_RANGE, ISP_OP_WRITE); return; }
    /* the whole frame is in proto_rx already: a tR stall here loses no byte */
    dst = FLASH_W + (offset >> 2);
    for (i = 0; i < (nbytes >> 2); i++)
        dst[i] = rd32(p + 4 + 4 * i);
    send_ack_empty();
}

static void cmd_read(const uint8_t *p, uint16_t len)
{
    uint32_t offset, nbytes, i;
    volatile uint32_t *src;
    if (len != 8) { send_err(ISP_ERR_BAD_LEN, ISP_OP_READ); return; }
    offset = rd32(p);
    nbytes = rd32(p + 4);
    if (!range_ok(offset, nbytes)) { send_err(ISP_ERR_BAD_RANGE, ISP_OP_READ); return; }
    src = FLASH_W + (offset >> 2);
    frame_begin(ISP_TYPE_DATA, (uint16_t)nbytes);
    for (i = 0; i < (nbytes >> 2); i++)
        frame_u32(src[i]);
    frame_end();
}

static void cmd_setcoef(const uint8_t *p, uint16_t len)
{
    int16_t h[ISP_NTAPS];
    uint32_t l1 = 0;
    int i;
    if (len != ISP_SETCOEF_BYTES) { send_err(ISP_ERR_BAD_LEN, ISP_OP_SETCOEF); return; }
    for (i = 0; i < ISP_NTAPS; i++) {
        h[i] = (int16_t)rd16(p + 2 * i);
        l1 += (uint32_t)(h[i] < 0 ? -(int32_t)h[i] : (int32_t)h[i]);
    }
    if (l1 > 32767u) { send_err(ISP_ERR_BAD_PARAM, ISP_OP_SETCOEF); return; }   /* 02-alg 1 */
    for (i = 0; i < ISP_NTAPS; i++)
        coef[i] = h[i];
    coef_valid = 1;
    hw_set_coef(coef);                                      /* Accel COEF (I1 2) */
    send_ack_empty();
}

/* HOST: raw pages (03-architecture 5) */
static void run_host(uint32_t start, uint32_t npages)
{
    uint32_t j, i;
    for (j = 0; j < npages; j++) {
        read_page(start + j, page_words);
        frame_begin(ISP_TYPE_RAW, (uint16_t)(4 + ISP_PAGE_BYTES));
        frame_u16((uint16_t)j);
        frame_u16(0);
        for (i = 0; i < ISP_PAGE_WORDS; i++)
            frame_u32(page_words[i]);
        frame_end();
    }
}

/* SW_ISP (03-architecture 5). Returns the number of reported events. */
static uint32_t run_sw(uint32_t start, uint32_t npages, int mode, uint16_t K, int32_t tau,
                       int hist, uint32_t *drop)
{
    int16_t  *xb = (int16_t *)page_words;
    int16_t  *x  = xb + SW_XPAD;                            /* page samples, 4-byte aligned */
    uint32_t *xw = page_words + SW_XPAD / 2;
    uint32_t j, total = 0;
    sw_begin(&sw, coef, mode, K, tau, ybuf, xb);
    if (hist && start > 0) {                                /* v3: filter history from page start - 1 (H read) */
        read_page(start - 1, xw);
        sw_carry(x);
    }
    *drop = 0;
    for (j = 0; j < npages; j++) {
        read_page(start + j, xw);                           /* 2 samples per word (I7) */
        sw_detect_page(x, j, &sw, j == npages - 1);
        sw_carry(x);
        if (sw.nev)
            send_events(j, sw.ev, sw.nev);
        total += sw.nev;
        *drop += sw.drop;
    }
    return total;
}

static uint32_t emit_total;                 /* staggered lookback: events sent so far */
static void emit_page(uint32_t j, const hw_ctx_t *c)
{
    if (c->nev)
        send_events(j, c->ev, c->nev);
    emit_total += c->nev;
}

/* HW_ISP (03-architecture 4). Returns -1 on timeout. */
static int run_hw(uint32_t start, uint32_t npages, int mode, uint16_t K, int32_t tau,
                  int hist, uint32_t *nev, uint32_t *drop)
{
    uint32_t j, total = 0;
    const uint32_t st = ((uint32_t)tau >> ISP_RM_TAU_ST_LSB) & ISP_RM_SHIFT_MAX;   /* 3.6.4 stagger (v4, I1 3) */
    tau &= ~(int32_t)(ISP_RM_SHIFT_MAX << ISP_RM_TAU_ST_LSB);
    hw_begin(&hw, mode, K, tau);
    if (mode == ISP_MODE_RUNNING && hist && st >= 2u) {
        uint32_t dsum = 0;                                  /* 02-algorithm 3.6.4: one run from c(start) */
        emit_total = 0;
        if (hw_detect_range_stagger(start, npages, &hw, st, &dsum, emit_page))
            return -1;
        *nev = emit_total;
        *drop = dsum;
        return 0;
    }
    if (mode == ISP_MODE_RUNNING && hist && npages > 1 && (((uint32_t)tau >> ISP_RM_TAU_L_LSB) & ISP_RM_L_MAX) != 0 &&
        (((uint32_t)tau >> ISP_RM_TAU_L_LSB) & ISP_RM_L_MAX) < ISP_RM_SLOTS) {
        uint32_t dsum = 0;                                  /* v3 staggered lookback (3.6.2): one run, q + L reads;
                                                               a one-page query takes the keep-bit path (fewer passes) */
        emit_total = 0;
        if (hw_detect_range_staggered(start, npages, &hw, &dsum, emit_page))
            return -1;
        *nev = emit_total;
        *drop = dsum;
        return 0;
    }
    if (mode == ISP_MODE_RUNNING && (((uint32_t)tau >> ISP_RM_TAU_L_LSB) & ISP_RM_L_MAX) != 0) {
        uint32_t dsum = 0;                                  /* v3 lookback (3.6.1): one run per requested page */
        for (j = 0; j < npages; j++) {
            if (hw_detect_page_lookback(start + j, j, &hw, hist, &dsum))
                return -1;
            if (hw.nev)
                send_events(j, hw.ev, hw.nev);
            total += hw.nev;
        }
        *nev = total;
        *drop = dsum;
        return 0;
    }
    if (hist && start > 0) {                                /* v3: filter history from page start - 1 (H read) */
        int16_t h15[ISP_NTAPS - 1];
        hw_read_history(start, h15);
        hw_set_history(h15);
    }
    for (j = 0; j < npages; j++) {
        if (hw_detect_page(start + j, j, &hw, j == npages - 1))
            return -1;
        if (hw.nev)
            send_events(j, hw.ev, hw.nev);
        total += hw.nev;
    }
    *nev = total;
    *drop = hw_drop();
    return 0;
}

static void cmd_detect(const uint8_t *p, uint16_t len)
{
    uint8_t  ex, mode;
    int      hist;
    uint16_t K, start, npages;
    int32_t  tau;
    uint32_t nev = 0, drop = 0, t_dev;

    if (len != ISP_DETECT_PAYLOAD_BYTES) { send_err(ISP_ERR_BAD_LEN, ISP_OP_DETECT); return; }
    ex     = p[0];
    mode   = p[1] & (uint8_t)~ISP_DETECT_FLAG_HISTORY;   /* bit 7: history flag (v3, I1) */
    hist   = (p[1] & ISP_DETECT_FLAG_HISTORY) != 0;
    K      = rd16(p + 2);
    tau    = (int32_t)rd32(p + 4);
    start  = rd16(p + 8);
    npages = rd16(p + 10);

    /* error order: exec, range, then mode / K / tau / coef for ISP exec (Q5) */
    if (ex != ISP_EXEC_HOST && ex != ISP_EXEC_SW_ISP && ex != ISP_EXEC_HW_ISP) {
        send_err(ISP_ERR_BAD_PARAM, ISP_OP_DETECT); return;
    }
    if (!(start < ISP_FLASH_PAGES && npages >= 1 && npages <= ISP_FLASH_PAGES &&
          start + npages <= ISP_FLASH_PAGES)) {
        send_err(ISP_ERR_BAD_RANGE, ISP_OP_DETECT); return;
    }
    if (ex != ISP_EXEC_HOST) {                              /* HOST ignores them (I1 3) */
        if ((mode != ISP_MODE_FIXED && mode != ISP_MODE_ADAPTIVE &&
             mode != ISP_MODE_ROBUST && mode != ISP_MODE_RUNNING) ||   /* ROBUST: V9 (02-alg 3.5) */
            (mode == ISP_MODE_RUNNING && (ex != ISP_EXEC_HW_ISP ||      /* v3 RUNNING (3.6): HW only */
                                          (tau & ~(ISP_RM_SHIFT_MAX | (ISP_RM_SHIFT_MAX << ISP_RM_TAU_SA_LSB) | (ISP_RM_SHIFT_MAX << ISP_RM_TAU_SS_LSB) |
                                                   (ISP_RM_L_MAX << ISP_RM_TAU_L_LSB) | ISP_RM_TAU_REV |
                                                   (ISP_RM_SHIFT_MAX << ISP_RM_TAU_ST_LSB))) != 0 ||
                                          (((tau >> ISP_RM_TAU_ST_LSB) & ISP_RM_SHIFT_MAX) >= 2 &&   /* 3.6.4: hist, rev = 0, 1 <= L <= (m-1) st */
                                           (!hist || (tau & ISP_RM_TAU_REV) || ((tau >> ISP_RM_TAU_L_LSB) & ISP_RM_L_MAX) == 0 ||
                                            ((tau >> ISP_RM_TAU_L_LSB) & ISP_RM_L_MAX) >
                                            (ISP_RM_SLOTS - 1) * ((tau >> ISP_RM_TAU_ST_LSB) & ISP_RM_SHIFT_MAX))) ||
                                          ((tau & ISP_RM_TAU_REV) &&                  /* 3.6.3: L = 0 only */
                                           ((tau >> ISP_RM_TAU_L_LSB) & ISP_RM_L_MAX) != 0))) ||
            (mode != ISP_MODE_FIXED && K < 1) ||
            (mode == ISP_MODE_FIXED && tau < 0) ||
            !coef_valid) {
            send_err(ISP_ERR_BAD_PARAM, ISP_OP_DETECT); return;
        }
    }

    CNT_RESET();                                            /* t_dev starts (I1 4) */
    proto_tx_clear();
    hw_close_pages();                                       /* every exec (I1 3, I3 2) */

    if (ex == ISP_EXEC_HOST) {
        run_host(start, npages);
    } else if (ex == ISP_EXEC_SW_ISP) {
        nev = run_sw(start, npages, mode, K, tau, hist, &drop);
    } else if (run_hw(start, npages, mode, K, tau, hist, &nev, &drop)) {
        send_err(ISP_ERR_HW_TIMEOUT, ISP_OP_DETECT);        /* request ends, no END */
        return;
    }

    t_dev = CNT_READ();                                     /* right before END */
    frame_begin(ISP_TYPE_END, ISP_END_PAYLOAD_BYTES);
    frame_u32(nev);
    frame_u32(t_dev);
    frame_u32(proto_t_tx);
    frame_u32(drop);
    frame_u16(npages);
    frame_u16(drop ? ISP_END_FLAG_DROP : 0);
    frame_end();
}

int main(void)
{
    uint8_t  op;
    uint16_t len;

    coef_valid = 0;
    for (;;) {
        proto_recv(&op, &len);
        switch (op) {
        case ISP_OP_PING:    cmd_ping(len);                 break;
        case ISP_OP_WRITE:   cmd_write(proto_rx, len);      break;
        case ISP_OP_READ:    cmd_read(proto_rx, len);       break;
        case ISP_OP_SETCOEF: cmd_setcoef(proto_rx, len);    break;
        case ISP_OP_DETECT:  cmd_detect(proto_rx, len);     break;
        default:             send_err(ISP_ERR_BAD_OP, op);  break;
        }
    }
    return 0;
}
