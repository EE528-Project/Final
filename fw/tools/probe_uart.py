"""Probe the I1 firmware byte by byte.  Usage:  python probe_uart.py COM9
Prints every byte the board sends back, in hex. A healthy PING answer is
    5a 01 04 00 00 00 01 00      (ACK, LEN 4, version 0x00010000)
"""
import sys
import time
import serial

port = sys.argv[1] if len(sys.argv) > 1 else "COM9"
s = serial.Serial(port, 115200, timeout=0.05)


def drain(tag, wait=1.0):
    got, t_end = bytearray(), time.time() + wait
    while time.time() < t_end:
        got += s.read(256)
    print(f"{tag:34s} -> {got.hex(' ') if got else '(nothing)'}")


PING = bytes([0xA5, 0x01, 0x00, 0x00])
drain("0. already waiting in the PC buffer", 0.5)
s.write(bytes(16))                       # 16 zero bytes: finish any half-received frame
drain("1. after 16 zero bytes")
for i in range(2):
    for b in PING:                       # one byte every 20 ms
        s.write(bytes([b]))
        time.sleep(0.02)
    drain(f"2.{i} PING, slow (20 ms per byte)")
for i in range(2):
    s.write(PING)                        # back to back
    drain(f"3.{i} PING, fast")
s.close()
