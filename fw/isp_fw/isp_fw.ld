/* isp_fw.ld - Team 16 firmware (from the P03 link.ld, P5)
 * Main memory M1: ISP_ADDR_MEM = 0x1000_0000, 64 KB (01-conventions 4.2).
 * The BIOS loads the image at 0x1000_0000 and jumps there (j 10000000). */
OUTPUT_ARCH("riscv")
ENTRY(_start)

MEMORY
{
    RAM (rwx) : ORIGIN = 0x10000000, LENGTH = 64K
}

SECTIONS
{
    .text : {
        *(.start)
        *(.text.startup*)
        *(.text*)
    } > RAM
    .rodata : { . = ALIGN(4); *(.rodata*) *(.srodata*) } > RAM
    .data   : { . = ALIGN(4); *(.data*) *(.sdata*) } > RAM
    .bss (NOLOAD) : {
        . = ALIGN(4);
        __bss_start = .;
        *(.sbss*) *(.bss*) *(COMMON)
        . = ALIGN(4);
        __bss_end = .;
    } > RAM
    __stack_top = ORIGIN(RAM) + LENGTH(RAM);
    /* keep at least 4 KB for the stack */
    ASSERT(__bss_end <= __stack_top - 4096, "firmware does not fit in 64 KB")
}
