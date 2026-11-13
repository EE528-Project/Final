/* ==========================================================================
 * baseline_sw/main.c  -  T5.0 MS1 SW baseline on the UNMODIFIED P03 board
 *
 * No flash, no accelerator: the first 8 pages of STAT (32 KB) are in a C header
 * (build/stat8.h, gen_stat8.py). The firmware speaks the same I1 protocol as
 * fw/isp_fw for the requests that make sense here, so the host side is the
 * normal P6 code:
 *     python -m isp.run exp E1 --port COMx --no-load      (results/E1_i1fw.csv)
 *     python -m isp.run detect --port COMx --exec SW --mode ADAPTIVE --k 4 --npages 8
 *
 *   PING            ACK (version)
 *   SETCOEF         ACK (the STAT coefficients are already set at boot)
 *   DETECT HOST     RAW pages from the header (02-alg / I1, no tR on P03)
 *   DETECT SW_ISP   EVENTS + END, same isp_sw.c as the main firmware (bit-exact)
 *   DETECT HW_ISP   ERR BAD_PARAM  (no accelerator on P03)
 *   start + npages  must be <= 8   (else ERR BAD_RANGE)
 *   WRITE / READ    ERR BAD_OP     (no flash on P03)
 * t_dev / t_tx exactly as in I1 (cycle counter 0x8000_0010 / 0x8000_0014).
 * ========================================================================== */
#include "types.h"
#include "isp_defs.h"
#include "proto.h"
#include "isp_sw.h"
#include "stat8.h"

static int16_t  coef[ISP_NTAPS];
static int16_t  xbuf[SW_BUF_LEN];
static int32_t  ybuf[ISP_PAGE_SAMPLES];
static sw_ctx_t sw;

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
    if (l1 > 32767u) { send_err(ISP_ERR_BAD_PARAM, ISP_OP_SETCOEF); return; }
    for (i = 0; i < ISP_NTAPS; i++) coef[i] = h[i];
    send_ack_empty();
}

static void cmd_detect(const uint8_t *p, uint16_t len)
{
    uint8_t  ex, mode;
    uint16_t K, start, npages;
    int32_t  tau;
    uint32_t j, i, nev = 0, drop = 0, t_dev;
    int16_t *x = xbuf + SW_XPAD;

    if (len != ISP_DETECT_PAYLOAD_BYTES) { send_err(ISP_ERR_BAD_LEN, ISP_OP_DETECT); return; }
    ex = p[0]; mode = p[1]; K = rd16(p + 2); tau = (int32_t)rd32(p + 4);
    start = rd16(p + 8); npages = rd16(p + 10);

    if (ex != ISP_EXEC_HOST && ex != ISP_EXEC_SW_ISP) {          /* no HW_ISP on P03 */
        send_err(ISP_ERR_BAD_PARAM, ISP_OP_DETECT); return;
    }
    if (!(start < STAT8_PAGES && npages >= 1 && start + npages <= STAT8_PAGES)) {
        send_err(ISP_ERR_BAD_RANGE, ISP_OP_DETECT); return;
    }
    if (ex == ISP_EXEC_SW_ISP &&
        ((mode != ISP_MODE_FIXED && mode != ISP_MODE_ADAPTIVE) ||
         (mode == ISP_MODE_ADAPTIVE && K < 1) || (mode == ISP_MODE_FIXED && tau < 0))) {
        send_err(ISP_ERR_BAD_PARAM, ISP_OP_DETECT); return;
    }

    CNT_RESET();
    proto_tx_clear();
    if (ex == ISP_EXEC_HOST) {
        for (j = 0; j < npages; j++) {
            const uint16_t *src = (const uint16_t *)(stat8_samples + (start + j) * ISP_PAGE_SAMPLES);
            frame_begin(ISP_TYPE_RAW, (uint16_t)(4 + ISP_PAGE_BYTES));
            frame_u16((uint16_t)j);
            frame_u16(0);
            for (i = 0; i < ISP_PAGE_SAMPLES; i++)
                frame_u16(src[i]);                                   /* int16 LE (I7) */
            frame_end();
        }
    } else {
        sw_begin(&sw, coef, mode, K, tau, ybuf, xbuf);
        for (j = 0; j < npages; j++) {
            const int16_t *src = stat8_samples + (start + j) * ISP_PAGE_SAMPLES;
            for (i = 0; i < ISP_PAGE_SAMPLES; i++)                 /* "page read" */
                x[i] = src[i];
            sw_detect_page(x, j, &sw, j + 1 == npages);
            sw_carry(x);
            if (sw.nev) {
                frame_begin(ISP_TYPE_EVENTS, (uint16_t)(4 + sw.nev * ISP_EVENT_BYTES));
                frame_u16((uint16_t)j);
                frame_u16((uint16_t)sw.nev);
                for (i = 0; i < sw.nev; i++) {
                    frame_u32(sw.ev[i].pos);
                    frame_u32((uint32_t)sw.ev[i].peak);
                }
                frame_end();
            }
            nev += sw.nev;
            drop += sw.drop;
        }
    }
    t_dev = CNT_READ();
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
    int i;
    for (i = 0; i < ISP_NTAPS; i++) coef[i] = stat8_coef[i];
    for (;;) {
        proto_recv(&op, &len);
        switch (op) {
        case ISP_OP_PING:
            if (len) send_err(ISP_ERR_BAD_LEN, op); else send_ack_u32(ISP_PROTO_VERSION);
            break;
        case ISP_OP_SETCOEF: cmd_setcoef(proto_rx, len); break;
        case ISP_OP_DETECT:  cmd_detect(proto_rx, len);  break;
        default:             send_err(ISP_ERR_BAD_OP, op); break;   /* WRITE / READ: no flash */
        }
    }
    return 0;
}
