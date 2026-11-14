# Team 16 firmware (P5) - build with the course RISC-V toolchain.
#   make                      -> build/isp_fw.hex (BIOS loader / $readmemh format)
#   make CROSS=riscv64-unknown-elf-     other toolchain prefix
#   make clean
# Load on the board like P03: BIOS -> send build/isp_fw.hex -> "j 10000000" at the epic> prompt,
# then talk I1 from the host (python -m isp.run ...).
#
# Build flow (P03 core workarounds, see ../README.md):
#   .c -> .s -> fix_mul_shadow.py -> .o -> link (--no-relax) -> check_image.py
#   The core drops a taken jump when the next instruction is decoded as a
#   multiply (mul, mulh, addi 32..63); the fixer puts a nop there and the
#   checker refuses any image that still has such a pair, or div/rem/FPU code.
MAKEFLAGS += --no-builtin-rules
.SUFFIXES:

CROSS   ?= riscv-none-embed-
CC      := $(CROSS)gcc
OBJCOPY := $(CROSS)objcopy
OBJDUMP := $(CROSS)objdump
PYTHON  ?= python3

LIB     := ../lib
TOOLS   := ../tools
NAME    := isp_fw
ARCH    := -march=rv32im -mabi=ilp32
CFLAGS  := -O2 $(ARCH) -mcmodel=medany -ffreestanding -fno-builtin -fno-strict-aliasing \
           -Wall -Wextra -I. -I$(LIB) $(EXTRA_CFLAGS)
LDFLAGS := $(ARCH) -nostdlib -nostartfiles -static -Wl,--no-relax -T $(NAME).ld \
           -Wl,-Map,build/$(NAME).map
CSRCS   := main.c proto.c isp_sw.c isp_hw.c isp_v9.c
OBJS    := build/start.o $(CSRCS:%.c=build/%.o)
HDRS    := proto.h isp_sw.h isp_hw.h isp_v9.h $(LIB)/isp_defs.h $(LIB)/types.h $(LIB)/memory_map.h

all: build/$(NAME).hex build/$(NAME).dis check

build:
	mkdir -p build

build/%.s: %.c $(HDRS) | build
	$(CC) $(CFLAGS) -S $< -o $@

build/start.s: start.s | build
	cp $< $@

build/%.fix.s: build/%.s $(TOOLS)/fix_mul_shadow.py
	$(PYTHON) $(TOOLS)/fix_mul_shadow.py $< $@

build/%.o: build/%.fix.s
	$(CC) $(ARCH) -c $< -o $@

build/$(NAME).elf: $(OBJS) $(NAME).ld
	$(CC) $(LDFLAGS) $(OBJS) -o $@

build/$(NAME).bin: build/$(NAME).elf
	$(OBJCOPY) -O binary $< $@

build/$(NAME).hex: build/$(NAME).bin
	$(PYTHON) $(TOOLS)/bin2hex.py $< $@

build/$(NAME).dis: build/$(NAME).elf
	$(OBJDUMP) -d $< > $@

check: build/$(NAME).elf
	$(PYTHON) $(TOOLS)/check_image.py $<

clean:
	rm -rf build

.PRECIOUS: build/%.s build/%.fix.s
.PHONY: all check clean
