/* ==========================================================================
 * p03_dmasort.c  -  P03 regression on the final SoC (SPEC P4 T4.4):
 *                   Bubble (SW) vs Bitonic (HW) vs Bitonic + DMA
 *
 *  Same flow and print format as the P03 uart_dmasort.c, with the P4 changes:
 *    - the DMA memory is the flash emulator (the 1 KB DMEM is gone):
 *      input  at flash offset IN_OFF, result at OUT_OFF (both in page 63)
 *    - DMA SRC / DST are byte addresses (I3): SRC = ADDR_FLASH + offset,
 *      DST = ISP_SORTER_DMA_DST (0x8000_0108 = sorter element 0)
 *    - the first DMA read of a flash page waits tR (TR_CYCLES = 2500), so the
 *      DMA case is run twice: "cold" (page closed, includes tR) and "warm"
 *      (page already open in the DMA port, same as the P03 DMEM case)
 *  NOTE: this writes 128 bytes at the end of the flash (page 63). Reload the
 *  data set afterwards (python -m isp.run load ...) before ISP experiments.
 *
 *  Ends with "RESULT: PASS" when all four sorted arrays are the same.
 * ========================================================================== */
#include "types.h"
#include "ascii.h"
#include "uart.h"
#include "isp_defs.h"
#include "dma_hw.h"

#define COUNTER_VAL (*((volatile uint32_t *)(ISP_ADDR_CNT + ISP_CNT_READ)))
#define COUNTER_RST (*((volatile uint32_t *)(ISP_ADDR_CNT + ISP_CNT_RESET)))

#define N           16
#define BUFFER_LEN  16
#define IN_OFF      (ISP_FLASH_BYTES - 128)     /* page 63: input  (16 words) */
#define OUT_OFF     (ISP_FLASH_BYTES - 64)      /* page 63: result (16 words) */

static const int32_t init_data[N] = {
    0x0b, 0x03, 0x10, 0x07, 0x01, 0x0e, 0x05, 0x0c,
    0x09, 0x02, 0x0f, 0x06, 0x0d, 0x04, 0x0a, 0x08
};

static void print_str(const char *s) { uwrite_int8s((const int8_t *)s); }
static void print_hex(uint32_t x)
{
    int8_t buffer[BUFFER_LEN];
    uwrite_int8s(uint32_to_ascii_hex(x, buffer, BUFFER_LEN));
}

static void print_array(const char *tag, const int32_t *a)
{
    for (int i = 0; i < N; i++) {
        print_str("  ");
        print_str(tag);
        print_hex((uint32_t)i);
        print_str(" => ");
        print_hex((uint32_t)a[i]);
        print_str("\r\n");
    }
}

static void print_result(const char *name, const int32_t *a, uint32_t cycle)
{
    print_str("======================\r\n");
    print_str(name);
    print_str(" Result:\r\n");
    print_array("OUT", a);
    print_str("\r\n");
    print_str(name);
    print_str(" Cycle: ");
    print_hex(cycle);
    print_str("\r\n======================\r\n");
}

static void bubble_sort(int32_t *a, int n)
{
    for (int i = 0; i < n - 1; i++)
        for (int j = 0; j < n - 1 - i; j++)
            if (a[j] > a[j + 1]) {
                int32_t t = a[j];
                a[j]     = a[j + 1];
                a[j + 1] = t;
            }
}

static void bitonic_sort_hw(int32_t *a)
{
    for (int i = 0; i < N; i++) SORTER_DATA[i] = a[i];
    SORTER_START = 0x1;
    while ((SORTER_DONE & 0x1) == 0);
    for (int i = 0; i < N; i++) a[i] = SORTER_DATA[i];
}

static void bitonic_sort_dma(void)
{
    dma_transfer(DMA_DIR_SRAM2PERI, IN_OFF, N);     /* flash -> sorter inputs  */
    SORTER_START = 0x1;
    while ((SORTER_DONE & 0x1) == 0);
    dma_transfer(DMA_DIR_PERI2SRAM, OUT_OFF, N);    /* sorter outputs -> flash */
}

static int same(const int32_t *a, const int32_t *b)
{
    for (int i = 0; i < N; i++)
        if (a[i] != b[i]) return 0;
    return 1;
}

int main(void)
{
    int32_t  in[N], a[N], r_bubble[N], r_bitonic[N], r_dma[N], r_dma2[N];
    uint32_t cyc;

    for (int i = 0; i < N; i++) in[i] = init_data[i];

    print_str("======================\r\n");
    print_str("Data Before Sorting:\r\n");
    print_array("IN", in);
    print_str("======================\r\n");

    /* 1) bubble sort in SW */
    for (int i = 0; i < N; i++) a[i] = in[i];
    COUNTER_RST = 0x1;
    bubble_sort(a, N);
    cyc = COUNTER_VAL;
    for (int i = 0; i < N; i++) r_bubble[i] = a[i];
    print_result("Bubble Sorter", a, cyc);

    /* 2) bitonic sorter, the CPU moves the data */
    for (int i = 0; i < N; i++) a[i] = in[i];
    COUNTER_RST = 0x1;
    bitonic_sort_hw(a);
    cyc = COUNTER_VAL;
    for (int i = 0; i < N; i++) r_bitonic[i] = a[i];
    print_result("Bitonic Sorter", a, cyc);

    /* 3) bitonic + DMA, cold: flash pages closed -> the first DMA read pays tR */
    for (int i = 0; i < N; i++) FLASH[IN_OFF / 4 + i] = in[i];   /* stage (not timed) */
    flash_close_pages();
    COUNTER_RST = 0x1;
    bitonic_sort_dma();
    cyc = COUNTER_VAL;
    for (int i = 0; i < N; i++) r_dma[i] = FLASH[OUT_OFF / 4 + i];
    print_result("Bitonic Sorter With DMA (flash page closed, incl. tR)", r_dma, cyc);

    /* 4) bitonic + DMA, warm: page 63 is still open in the DMA port */
    for (int i = 0; i < N; i++) FLASH[OUT_OFF / 4 + i] = 0;
    COUNTER_RST = 0x1;
    bitonic_sort_dma();
    cyc = COUNTER_VAL;
    for (int i = 0; i < N; i++) r_dma2[i] = FLASH[OUT_OFF / 4 + i];
    print_result("Bitonic Sorter With DMA (flash page open)", r_dma2, cyc);

    if (same(r_bubble, r_bitonic) && same(r_bubble, r_dma) && same(r_bubble, r_dma2))
        print_str("RESULT: PASS\r\n");
    else
        print_str("RESULT: FAIL\r\n");

    while (1);   /* do not return (start.s would loop, but keep the P03 habit) */
    return 0;
}
