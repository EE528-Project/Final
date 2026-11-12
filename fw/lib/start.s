    .section .start
    .global  _start
_start:
    li   sp, 0x10010000      # top of the 64 KB SRAM (AWIDTH = 16)
    jal  ra, main
1:  j    1b
