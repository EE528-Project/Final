# T5.0 MS1 baseline firmware for the UNMODIFIED P03 board (no flash, no accel).
#   cd host && python -m isp.gen        (vectors/STAT first)
#   make                                -> build/baseline_sw.hex
# Same build flow as fw/isp_fw (fix_mul_shadow.py + check_image.py).
MAKEFLAGS += --no-builtin-rules
.SUFFIXES:

CROSS   ?= riscv-none-embed-
CC      := $(CROSS)gcc
OBJCOPY := $(CROSS)objcopy
OBJDUMP := $(CROSS)objdump
PYTHON  ?= python3

LIB     := ../lib
TOOLS   := ../tools
ISPFW   := ../isp_fw
NAME    := baseline_sw
ARCH    := -march=rv32im -mabi=ilp32
CFLAGS  := -O2 $(ARCH) -mcmodel=medany -ffreestanding -fno-builtin -fno-strict-aliasing \
           -Wall -Wextra -I. -Ibuild -I$(ISPFW) -I$(LIB) -DISP_SW_NO_ROBUST
LDFLAGS := $(ARCH) -nostdlib -nostartfiles -static -Wl,--no-relax -T $(ISPFW)/isp_fw.ld \
           -Wl,-Map,build/$(NAME).map
OBJS    := build/start.o build/main.o build/proto.o build/isp_sw.o

all: build/$(NAME).hex build/$(NAME).dis

build:
	mkdir -p build

build/stat8.h: gen_stat8.py ../../vectors/STAT/samples.bin | build
	$(PYTHON) gen_stat8.py

../../vectors/STAT/samples.bin:
	@echo "vectors missing: cd host && python -m isp.gen" && false

build/start.s: $(ISPFW)/start.s | build
	cp $< $@
build/main.s: main.c build/stat8.h | build
	$(CC) $(CFLAGS) -S $< -o $@
build/proto.s: $(ISPFW)/proto.c $(ISPFW)/proto.h | build
	$(CC) $(CFLAGS) -S $< -o $@
build/isp_sw.s: $(ISPFW)/isp_sw.c $(ISPFW)/isp_sw.h | build
	$(CC) $(CFLAGS) -S $< -o $@

build/%.fix.s: build/%.s $(TOOLS)/fix_mul_shadow.py
	$(PYTHON) $(TOOLS)/fix_mul_shadow.py $< $@
build/%.o: build/%.fix.s
	$(CC) $(ARCH) -c $< -o $@

build/$(NAME).elf: $(OBJS) $(ISPFW)/isp_fw.ld
	$(CC) $(LDFLAGS) $(OBJS) -o $@
	$(PYTHON) $(TOOLS)/check_image.py $@

build/$(NAME).bin: build/$(NAME).elf
	$(OBJCOPY) -O binary $< $@
build/$(NAME).hex: build/$(NAME).bin
	$(PYTHON) $(TOOLS)/bin2hex.py $< $@
build/$(NAME).dis: build/$(NAME).elf
	$(OBJDUMP) -d $< > $@

clean:
	rm -rf build

.PRECIOUS: build/%.s build/%.fix.s
.PHONY: all clean
