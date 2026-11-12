/* ==========================================================================
 * proto.h  -  I1 UART protocol, device side (P5 T5.1), and the MMIO helpers
 *             shared by the firmware (cycle counter, UART).
 *
 *   Host -> Device :  [SYNC_REQ 0xA5] [OP   u8] [LEN u16 LE] [payload]
 *   Device -> Host :  [SYNC_RSP 0x5A] [TYPE u8] [LEN u16 LE] [payload]
 * ========================================================================== */
#ifndef PROTO_H_
#define PROTO_H_

#include "types.h"
#include "isp_defs.h"
#include "memory_map.h"        /* P03 151_library: UART register map */

#define REG32(a)      (*((volatile uint32_t *)(a)))

/* cycle counter (01-conventions 4.2: read +0, reset +4) */
#define CNT_READ()    REG32(ISP_ADDR_CNT + ISP_CNT_READ)
#define CNT_RESET()   (REG32(ISP_ADDR_CNT + ISP_CNT_RESET) = 1u)

/* cycles spent inside the frame send functions since the last proto_tx_clear
 * (I1 END.t_tx) */
extern uint32_t proto_t_tx;
static inline void proto_tx_clear(void) { proto_t_tx = 0; }

/* receive buffer: largest payload is WRITE (4 + RW_MAX_BYTES = LEN_MAX) */
extern uint8_t proto_rx[ISP_LEN_MAX];

/* Wait for the next frame. Bytes before SYNC_REQ are dropped (I1 1).
 * LEN > LEN_MAX: ERR BAD_LEN is sent at once, only the header is consumed
 * (the host's fake device does the same), and the search goes on.
 * On return the payload is in proto_rx. */
void proto_recv(uint8_t *op, uint16_t *len);

/* device -> host frames. t_tx counts from frame_begin to frame_end. */
void frame_begin(uint8_t type, uint16_t len);
void frame_u8(uint8_t v);
void frame_u16(uint16_t v);
void frame_u32(uint32_t v);
void frame_end(void);

void send_ack_empty(void);
void send_ack_u32(uint32_t v);
void send_err(uint8_t code, uint8_t op);

/* little-endian payload readers */
static inline uint16_t rd16(const uint8_t *p) { return (uint16_t)(p[0] | (p[1] << 8)); }
static inline uint32_t rd32(const uint8_t *p)
{
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}

#endif
