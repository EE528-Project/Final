# start.s - Team 16 firmware entry (from the P03 start.s, P5)
#   sp   = top of the 64 KB main memory (__stack_top, isp_fw.ld)
#   .bss = 0  (the BIOS loader only copies the image, .bss is not in it)
#   main never returns; if it does, stay here (P03: a return would run into
#   the next function and print garbage forever)
    .section .start
    .global  _start
_start:
    la    sp, __stack_top
    la    t0, __bss_start
    la    t1, __bss_end
1:  bgeu  t0, t1, 2f
    sw    zero, 0(t0)
    addi  t0, t0, 4
    j     1b
2:  jal   ra, main
3:  j     3b
