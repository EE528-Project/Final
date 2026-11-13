"""MS1 (T6.0): run isp.run against the unchanged P03 board, with 2 stop bits on the PC side.

The P03 UART receiver (uart_receiver.v of P03) goes back to IDLE only at the end of the
stop bit. The board's USB UART is a hair faster than the FPGA (FTDI 115,385 baud vs FPGA
115,207), so in a request whose bytes come back to back the next start bit begins before
that, the receiver misses it and mis-frames the byte (PING a5 01 00 00 arrives as
a5 40 00). One extra stop bit per byte gives it the idle time. Only the short PC -> board
requests are affected; the board -> PC data (RAW, EVENTS) is unchanged, so the timings
are not.

The final SoC has the receiver fixed (hw/.../uart_receiver.v, 2026-11-13): use the
normal `python -m isp.run` there.

    cd host
    python baseline/run2stop.py exp E1 --port COM9 --no-load
    python baseline/run2stop.py exp E2 --port COM9 --no-load --npages 8

Arguments are exactly those of `python -m isp.run` (SPEC/parts/P6-host.md).
"""
import sys
from pathlib import Path

import serial

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))      # host/ -> import isp
from isp import proto, run                                         # noqa: E402


def open_serial(port, baud=115200, timeout=0.05):
    return serial.Serial(port, baud, bytesize=8, parity="N",
                         stopbits=serial.STOPBITS_TWO, timeout=timeout)


if __name__ == "__main__":
    proto.open_serial = open_serial
    run.main(sys.argv[1:])
