#ifndef MEMORY_MAP_H_
#define MEMORY_MAP_H_
#include "types.h"
/* Memory map used by this SoC (PRJ02): UART @0x8000_0000, counter @0x8000_0010 */
#define COUNTER_VAL   (*((volatile uint32_t *)0x80000010))
#define COUNTER_RST   (*((volatile uint32_t *)0x80000014))
#define CYCLE_COUNTER COUNTER_VAL

#define URECV_CTRL (*((volatile uint32_t *)0x80000000) & 0x02)
#define UTRAN_CTRL (*((volatile uint32_t *)0x80000000) & 0x01)
#define URECV_DATA (*((volatile uint32_t *)0x80000004) & 0xFF)
#define UTRAN_DATA (*((volatile uint32_t *)0x80000008))
#endif
