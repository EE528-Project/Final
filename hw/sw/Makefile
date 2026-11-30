# On-target test programs for the final SoC (P4). Same build flow as fw/isp_fw:
#   .c -> .s -> fix_mul_shadow.py -> .o -> link -> check_image.py -> .hex
#   make                     all programs  -> build/<prog>.hex
#   make PROGS=soc_selftest  one program
#   make CROSS=riscv64-unknown-elf-
# Load like any P03 program (BIOS -> send build/<prog>.hex -> j 10000000)
# and watch the terminal (115200 8N1).
MAKEFLAGS += --no-builtin-rules
.SUFFIXES:

CROSS   ?= riscv-none-embed-
CC      := $(CROSS)gcc
OBJCOPY := $(CROSS)objcopy
OBJDUMP := $(CROSS)objdump
PYTHON  ?= python3

FW      := ../../fw
LIB     := $(FW)/lib
TOOLS   := $(FW)/tools
ISPFW   := $(FW)/isp_fw
ARCH    := -march=rv32im -mabi=ilp32
CFLAGS  := -O2 $(ARCH) -mcmodel=medany -ffreestanding -fno-builtin -fno-strict-aliasing \
           -Wall -Wextra -I. -I$(LIB) -I$(ISPFW)
LDFLAGS := $(ARCH) -nostdlib -nostartfiles -static -Wl,--no-relax -T $(ISPFW)/isp_fw.ld

PROGS   ?= p03_dmasort soc_selftest bench_page page_agree page_agree_flash rm_check_flash power_loop
COMMON  := start uart ascii
# extra objects per program
EXTRA_soc_selftest := isp_sw isp_hw isp_v9
EXTRA_bench_page   := isp_sw isp_hw_prof isp_v9
EXTRA_page_agree   := isp_sw isp_hw isp_v9
EXTRA_page_agree_flash := isp_sw isp_hw isp_v9
EXTRA_rm_check_flash := isp_sw isp_hw isp_v9
EXTRA_power_loop   := isp_sw isp_hw isp_v9

all: $(PROGS:%=build/%.hex)

build:
	mkdir -p build

build/start.s: $(ISPFW)/start.s | build
	cp $< $@
build/uart.s: $(LIB)/uart.c | build
	$(CC) $(CFLAGS) -S $< -o $@
build/ascii.s: $(LIB)/ascii.c | build
	$(CC) $(CFLAGS) -S $< -o $@
build/isp_sw.s: $(ISPFW)/isp_sw.c $(ISPFW)/isp_sw.h $(LIB)/isp_defs.h | build
	$(CC) $(CFLAGS) -S $< -o $@
build/isp_hw.s: $(ISPFW)/isp_hw.c $(ISPFW)/isp_hw.h $(LIB)/isp_defs.h | build
	$(CC) $(CFLAGS) -S $< -o $@
build/isp_hw_prof.s: $(ISPFW)/isp_hw.c $(ISPFW)/isp_hw.h $(LIB)/isp_defs.h | build
	$(CC) $(CFLAGS) -DISP_HW_PROFILE -S $< -o $@
build/isp_v9.s: $(ISPFW)/isp_v9.c $(ISPFW)/isp_v9.h $(LIB)/isp_defs.h | build
	$(CC) $(CFLAGS) -S $< -o $@
# programs include isp_hw.h / isp_sw.h (hw_ctx_t layout) and isp_defs.h: rebuild them when those change (2026-11-30:
# a stale rm_check_flash.s against a grown hw_ctx_t read nev from the wrong offset)
HDRS    := $(ISPFW)/isp_hw.h $(ISPFW)/isp_sw.h $(ISPFW)/isp_v9.h $(LIB)/isp_defs.h
build/%.s: %.c $(HDRS) | build
	$(CC) $(CFLAGS) -S $< -o $@

build/%.fix.s: build/%.s $(TOOLS)/fix_mul_shadow.py
	$(PYTHON) $(TOOLS)/fix_mul_shadow.py $< $@
build/%.o: build/%.fix.s
	$(CC) $(ARCH) -c $< -o $@

.SECONDEXPANSION:
build/%.elf: build/%.o $$(addprefix build/,$$(addsuffix .o,$$(COMMON) $$(EXTRA_$$*)))
	$(CC) $(LDFLAGS) -Wl,-Map,build/$*.map $^ -o $@
	$(PYTHON) $(TOOLS)/check_image.py $@
	$(OBJDUMP) -d $@ > build/$*.dis

build/%.bin: build/%.elf
	$(OBJCOPY) -O binary $< $@
build/%.hex: build/%.bin
	$(PYTHON) $(TOOLS)/bin2hex.py $< $@

clean:
	rm -rf build

.PRECIOUS: build/%.s build/%.fix.s build/%.o build/%.elf build/%.bin
.PHONY: all clean
