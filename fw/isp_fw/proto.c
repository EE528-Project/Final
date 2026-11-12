/* ==========================================================================
 * proto.c  -  I1 framing (P5 T5.1)
 *
 * UART: P03 uart_mmio_wrapper (REG0 status {rx valid, tx ready}, REG1 rx data,
 * REG2 tx data), polled. The receiver holds one byte; the firmware reads every
 * byte of a request before it does anything slow (WRITE data is buffered first
 * and written to the flash after the whole frame is in), so no byte is lost even
 * though the first flash access of a page stalls the core for tR.
 * ========================================================================== */
#include "proto.h"

uint32_t proto_t_tx;
uint8_t  proto_rx[ISP_LEN_MAX];

static uint32_t tx_t0;

static inline uint8_t uart_getc(void)
{
    while (!URECV_CTRL) ;
    return (uint8_t)URECV_DATA;
}

static inline void uart_putc(uint8_t c)
{
    while (!UTRAN_CTRL) ;
    UTRAN_DATA = c;
}

void proto_recv(uint8_t *op, uint16_t *len)
{
    for (;;) {
        uint32_t i, n;
        uint8_t  o;
        if (uart_getc() != ISP_SYNC_REQ)
            continue;                                   /* resync on SYNC */
        o = uart_getc();
        n = uart_getc();
        n |= (uint32_t)uart_getc() << 8;
        if (n > ISP_LEN_MAX) {                          /* cannot buffer it */
            send_err(ISP_ERR_BAD_LEN, o);
            continue;
        }
        for (i = 0; i < n; i++)
            proto_rx[i] = uart_getc();
        *op = o;
        *len = (uint16_t)n;
        return;
    }
}

void frame_begin(uint8_t type, uint16_t len)
{
    tx_t0 = CNT_READ();
    uart_putc(ISP_SYNC_RSP);
    uart_putc(type);
    uart_putc((uint8_t)len);
    uart_putc((uint8_t)(len >> 8));
}

void frame_u8(uint8_t v)
{
    uart_putc(v);
}

void frame_u16(uint16_t v)
{
    uart_putc((uint8_t)v);
    uart_putc((uint8_t)(v >> 8));
}

void frame_u32(uint32_t v)
{
    uart_putc((uint8_t)v);
    uart_putc((uint8_t)(v >> 8));
    uart_putc((uint8_t)(v >> 16));
    uart_putc((uint8_t)(v >> 24));
}

void frame_end(void)
{
    /* Wait until the last byte has left the UART, so the time is counted
     * where it is spent. REG0 "tx ready" is registered: right after a REG2
     * write it can still read 1 for one load, and it is 1 for exactly one
     * clock when a pending byte starts. Two loads in a row that both read 1
     * therefore mean "transmitter idle and nothing pending". */
    while (!(UTRAN_CTRL && UTRAN_CTRL)) ;
    proto_t_tx += CNT_READ() - tx_t0;
}

void send_ack_empty(void)
{
    frame_begin(ISP_TYPE_ACK, 0);
    frame_end();
}

void send_ack_u32(uint32_t v)
{
    frame_begin(ISP_TYPE_ACK, 4);
    frame_u32(v);
    frame_end();
}

void send_err(uint8_t code, uint8_t op)
{
    frame_begin(ISP_TYPE_ERR, 2);
    frame_u8(code);
    frame_u8(op);
    frame_end();
}
