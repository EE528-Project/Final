#ifndef DMA_HW_H_
#define DMA_HW_H_
/* ==========================================================================
 * dma_hw.h  -  P03 register map (bitonic sorter + DMA controller), updated
 *              for the final SoC (SPEC P4, I3):
 *   - the DMEM (0x8000_1000) is gone: the DMA memory side is the flash
 *     emulator (ADDR_FLASH, 256 KB)
 *   - SRC / DST are BYTE addresses: SRC = ADDR_FLASH + offset,
 *     DST = ISP_SORTER_DMA_DST (0x8000_0108 = sorter input/output 0)
 *   - REG0 bit2 PSEL (0 = sorter, 1 = ISP accelerator), FLASH_CTRL (0x10)
 * ========================================================================== */
#include "types.h"
#include "isp_defs.h"

/* ---- Bitonic sorter (D08), M6 : 0x8000_0100 ~ 0x8000_01FF (P03 map) ---- */
#define SORTER_START (*((volatile uint32_t *)(ISP_ADDR_SORTER + 0x0)))   /* W : bit0 = 1 -> start */
#define SORTER_DONE  (*((volatile uint32_t *)(ISP_ADDR_SORTER + 0x4)))   /* R : bit0 = done       */
#define SORTER_DATA  ((volatile int32_t *)ISP_SORTER_DMA_DST)           /* W input[i] / R output[i] */

/* ---- DMA controller CSR, M7 (I3) ---- */
#define DMA_REG(off) (*((volatile uint32_t *)(ISP_ADDR_DMA + (off))))
#define DMA_CTRL     DMA_REG(ISP_DMA_REG0)
#define DMA_LEN      DMA_REG(ISP_DMA_LEN)
#define DMA_SRC      DMA_REG(ISP_DMA_SRC)
#define DMA_DST      DMA_REG(ISP_DMA_DST)
#define DMA_FLASH    DMA_REG(ISP_DMA_FLASH_CTRL)

#define DMA_EN            ISP_DMA_EN
#define DMA_DIR_SRAM2PERI 0u              /* memory (flash) -> peripheral */
#define DMA_DIR_PERI2SRAM ISP_DMA_DIR     /* peripheral -> memory (flash) */

/* ---- flash emulator, M9 : 0x2000_0000 ~ 0x2003_FFFF (256 KB) ---- */
#define FLASH        ((volatile int32_t *)ISP_ADDR_FLASH)

/* Start one DMA transfer between the flash and the SORTER (PSEL = 0) and wait.
 *   dir        : DMA_DIR_SRAM2PERI (flash -> sorter) or DMA_DIR_PERI2SRAM
 *   flash_byte : byte offset inside the flash (word aligned)
 *   len        : number of words
 * The first read of a flash page costs TR_CYCLES (page open, I4).            */
static inline void dma_transfer(uint32_t dir, uint32_t flash_byte, uint32_t len)
{
    DMA_LEN  = len;
    DMA_SRC  = ISP_ADDR_FLASH + flash_byte;
    DMA_DST  = ISP_SORTER_DMA_DST;
    DMA_CTRL = dir | DMA_EN;              /* PSEL = 0 : sorter             */
    while (DMA_CTRL & ISP_DMA_BUSY);      /* BUSY reads 0 when finished    */
}

/* Close the open flash pages of both ports (I3 FLASH_CTRL). */
static inline void flash_close_pages(void)
{
    DMA_FLASH = ISP_DMA_CLOSE_PAGES;
}

#endif
