# P5 T5.2 pre-check: build isp_sw.c for the PC and compare with the Golden files.
#   make            build + run   (vectors: cd host && python -m isp.gen && python -m isp.golden --all)
#   make VDIR=...   other vector folder
CC     ?= gcc
VDIR   ?= ../../../vectors
CFLAGS := -O2 -Wall -Wextra -std=c99 -DISP_HOST_TEST -I.. -I../../lib

all: run

build/test_isp_sw: test_isp_sw.c ../isp_sw.c ../isp_sw.h ../isp_v9.c ../isp_v9.h ../../lib/isp_defs.h
	mkdir -p build
	$(CC) $(CFLAGS) test_isp_sw.c ../isp_sw.c ../isp_v9.c -o $@

run: build/test_isp_sw
	./build/test_isp_sw $(VDIR)

clean:
	rm -rf build

.PHONY: all run clean
