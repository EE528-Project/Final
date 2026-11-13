#!/usr/bin/env python3
"""Load a program into the SoC main memory through the P03 BIOS, and optionally run it.

Same job as the course loader script (use whichever you prefer). The BIOS protocol
below was read out of bios_mem.v (prompt "epic> "); the BIOS echoes every character:

    file <hex address> <decimal byte count>\\r   then 8 hex characters per 32-bit word
    j <hex address>\\r                           jump to the program

The BIOS echoes every character, and the echo runs at the line rate, so the BIOS falls
behind on a continuous stream at ANY baud rate and starts losing characters (simulated in
hw/tb/mine/tb_soc_bios.v: 115200, 230400, 460800 and 921600 all fail without pauses). This script
therefore pauses after every word (--word-gap-ms, default 0.5 ms on top of the time the
word needs on the wire), and compares the BIOS echo with what it sent, so a lost character
is reported instead of leaving a broken program in memory.

Examples (Windows: --port COM5, Linux: --port /dev/ttyUSB1):

    python fw/tools/load_hex.py --port COM5 hw/sw/build/soc_selftest.hex --run --monitor 20
    python fw/tools/load_hex.py --port COM5 fw/isp_fw/build/isp_fw.hex --run
    python fw/tools/load_hex.py --port COM5 --baud 921600 fw/isp_fw/build/isp_fw.hex --run

--monitor S prints what the program sends for up to S seconds and stops after the line
that starts with "RESULT:" (exit code 0 only for "RESULT: PASS"). Do not use --monitor
with isp_fw: that firmware talks the binary I1 protocol (python -m isp.run ...).

--dump FILE writes the byte stream instead of opening a port, one 9-bit hex value per
line: 0x100 = wait for the prompt, 0x101 = word gap (replayed by tb_soc_bios.v).
A real port needs pyserial (pip install pyserial).
"""
import argparse
import sys
import time

PROMPT = b"epic> "
WAIT, GAP = 0x100, 0x101  # stream markers
ADDR = 0x1000_0000        # main memory (the BIOS jumps here with "j 10000000")


def read_words(path):
    words = []
    with open(path) as f:
        for n, line in enumerate(f, 1):
            t = line.strip()
            if not t or t.startswith("//"):
                continue
            if len(t) != 8 or any(c not in "0123456789abcdefABCDEF" for c in t):
                sys.exit(f"{path}:{n}: expected 8 hex digits per line, got {t!r}")
            words.append(t.lower())
    if not words:
        sys.exit(f"{path}: no words")
    return words


def make_stream(words, addr, run, gap):
    """Everything sent to the BIOS, with WAIT / GAP markers."""
    s = [0x0D, WAIT]                                   # Enter -> a fresh prompt
    s += f"file {addr:08x} {4 * len(words)}\r".encode()
    for w in words:
        if gap:
            s.append(GAP)
        s += w.encode()
    s.append(WAIT)                                     # BIOS is back at the prompt
    if run:
        s += f"j {addr:08x}\r".encode()
    return s


def wait_prompt(ser, got, start, timeout, quiet=0.15, stall=2.0):
    """Collect bytes into `got` until "epic> " (searched from `start`) came and the
    line is quiet. False after `timeout` s, or after `stall` s of silence without a prompt."""
    seen = got.find(PROMPT, start) >= 0
    t_end, t_last = time.time() + timeout, time.time()
    while time.time() < t_end:
        b = ser.read(ser.in_waiting or 1)
        if b:
            got += b
            t_last = time.time()
            if got.find(PROMPT, start) >= 0:
                seen = True
        elif seen and time.time() - t_last >= quiet:
            return True
        elif not seen and time.time() - t_last >= stall:
            return False
    return False


def send(ser, stream, gap_s, timeout):
    """Send the stream. Returns (BIOS output of the 'file' segment, prompt came back).
    At a GAP marker: wait until the bytes written so far are on the wire, plus gap_s."""
    got, seg, seg_start, chunk = bytearray(), 0, 0, []
    s_per_byte = 11.0 / ser.baudrate                   # start + 8 data + 2 stop bits

    def flush():
        n = len(chunk)
        for i in range(0, n, 256):
            ser.write(bytes(chunk[i:i + 256]))
            got.extend(ser.read(ser.in_waiting))
        chunk.clear()
        return n

    for v in stream + [None]:
        n = flush() if v in (None, WAIT, GAP) else 0
        if v == GAP:
            time.sleep(n * s_per_byte + gap_s)
        elif v == WAIT:
            ok = wait_prompt(ser, got, seg_start, timeout)
            if seg == 0 and not ok:
                sys.exit("no 'epic> ' prompt: is the board in the BIOS? Press BTN0 (reset), "
                         "close other terminals on this port, check --baud")
            if seg == 1:
                return bytes(got[seg_start:]), ok
            seg += 1
            seg_start = len(got)
        elif v is not None:
            chunk.append(v)
    raise AssertionError("stream without a second WAIT")


def check_echo(file_out, words, prompt_back):
    """The BIOS echoes 'file ...\\r\\n', then every data character, then prints 'epic> '.
    A lost character leaves the BIOS waiting for more data (no prompt)."""
    text = file_out.decode("ascii", "replace")
    head = text.find("\r\n")
    if head < 0:
        return False, "the BIOS did not answer the file command"
    echo = text[head + 2:]
    if prompt_back:
        echo = echo[:echo.rfind(PROMPT.decode())]
    echo = echo.replace("\r", "").replace("\n", "")
    data = "".join(words)
    if prompt_back and echo == data:
        return True, ""
    first = next((i for i in range(min(len(echo), len(data))) if echo[i] != data[i]),
                 min(len(echo), len(data)))
    return False, (f"the BIOS echo differs from the data from character {first} on "
                   f"({len(data) - len(echo)} of {len(data)} characters lost)")


def monitor(ser, seconds):
    line, t_end = b"", time.time() + seconds
    while time.time() < t_end:
        b = ser.read(ser.in_waiting or 1)
        if not b:
            continue
        sys.stdout.write(b.decode("ascii", "replace"))
        sys.stdout.flush()
        line += b
        while b"\n" in line:
            first, line = line.split(b"\n", 1)
            if first.strip().startswith(b"RESULT:"):
                return b"PASS" in first
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("hex", help="program image, one 32-bit word per line (8 hex digits)")
    ap.add_argument("--port", help="serial port (COM5, /dev/ttyUSB1, ...)")
    ap.add_argument("--baud", type=int, default=115200, help="must match the bitstream")
    ap.add_argument("--run", action="store_true", help="jump to the program after loading")
    ap.add_argument("--monitor", type=float, default=0, metavar="S",
                    help="after --run, print the program output for up to S seconds")
    ap.add_argument("--word-gap-ms", type=float, default=0.5, metavar="G",
                    help="pause after every word, in ms (default 0.5; 0 = no pause: the BIOS "
                         "then loses characters)")
    ap.add_argument("--timeout", type=float, default=10, help="seconds to wait for a prompt")
    ap.add_argument("--dump", metavar="FILE", help="write the byte stream, do not open a port")
    a = ap.parse_args()

    words = read_words(a.hex)
    if a.dump:
        stream = make_stream(words, ADDR, a.run, a.word_gap_ms > 0)
        with open(a.dump, "w") as f:
            f.writelines(f"{v:03x}\n" for v in stream)
        print(f"{a.dump}: {len(stream)} entries ({len(words)} words)")
        return
    if not a.port:
        ap.error("--port is required (or --dump)")
    import serial                                       # pyserial
    # 2 stop bits: the board's UART receiver misses a start bit that follows the
    # previous stop bit immediately (back-to-back bytes from a PC that is a hair
    # faster); one extra idle bit per byte avoids it.
    with serial.Serial(a.port, a.baud, stopbits=serial.STOPBITS_TWO, timeout=0.05) as ser:
        t0 = time.time()
        ser.reset_input_buffer()
        stream = make_stream(words, ADDR, False, a.word_gap_ms > 0)   # jump after the check
        file_out, prompt_back = send(ser, stream, a.word_gap_ms / 1000, a.timeout)
        ok, why = check_echo(file_out, words, prompt_back)
        if not ok:
            with open("load_hex_bios_output.txt", "wb") as f:   # for debugging
                f.write(file_out)
            print(f"BIOS output after the file command ({len(file_out)} bytes, saved to "
                  f"load_hex_bios_output.txt), first 120: {file_out[:120]!r}, "
                  f"last 60: {file_out[-60:]!r}, prompt came back: {prompt_back}")
            sys.exit(f"LOAD FAILED: {why}. Press BTN0 (reset) and load again "
                     f"with a longer pause, e.g. --word-gap-ms {max(2.0, 4 * a.word_gap_ms):g}")
        print(f"loaded {len(words)} words ({4 * len(words)} bytes) at 0x{ADDR:08x} "
              f"in {time.time() - t0:.1f} s, echo verified")
        if a.run:
            ser.write(f"j {ADDR:08x}\r".encode())
            ser.flush()
            print("jumped to 0x%08x" % ADDR)
            if a.monitor > 0:
                ok = monitor(ser, a.monitor)
                print()
                if ok is None:
                    print(f"(no RESULT line within {a.monitor:g} s)")
                    sys.exit(2)
                sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
