OUTPUT_ARCH("riscv")
ENTRY(_start)
SECTIONS
{
    . = 0x10000000;
    .text : {
        *(.start)
        *(.text.startup*)
        *(.text*)
    }
    .rodata : { *(.rodata*) *(.srodata*) }
    .data   : { *(.data*) *(.sdata*) }
    .bss    : { *(.sbss*) *(.bss*) *(COMMON) }
}
