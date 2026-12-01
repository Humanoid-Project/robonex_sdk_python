#!/usr/bin/env python3
import argparse
import os
import select
import sys
import termios
import time

from robonex_sdk_py.sensors.imu import DEFAULT_IMU_BAUDRATE, DEFAULT_IMU_PORT

DEFAULT_PORT = DEFAULT_IMU_PORT
BAUDS = {115200: termios.B115200, 230400: termios.B230400, 460800: termios.B460800, 921600: termios.B921600}
MAX_RATE_HZ = {0x40: 400, 0x41: 200}
FRAME_HEAD = 0xFC
FRAME_TAIL = 0xFD


def parse_args():
    p = argparse.ArgumentParser(description="Read or change the N100 output-rate settings over its serial port.")
    p.add_argument("--port", default=DEFAULT_PORT)
    p.add_argument("--baud", type=int, choices=sorted(BAUDS), default=DEFAULT_IMU_BAUDRATE)
    p.add_argument("--rate", nargs=2, action="append", default=[], metavar=("MSG", "HZ"),
                   help="Set a message output rate; MSG is hex: --rate 40 400 --rate 41 200 "
                        "(40 IMU max 400 Hz, 41 AHRS max 200 Hz)")
    p.add_argument("--save", action="store_true", help="Save the current settings to flash (#fsave) after a check")
    p.add_argument("--verify", type=float, default=0.0, metavar="SECONDS",
                   help="Count 0x40/0x41 frame rates passively for this many seconds (no config mode)")
    args = p.parse_args()
    rates = []
    for msg_text, hz_text in args.rate:
        try:
            msg, hz = int(msg_text, 16), int(hz_text)
        except ValueError:
            p.error(f"--rate {msg_text} {hz_text}: MSG must be hex and HZ an integer")
        if msg not in MAX_RATE_HZ:
            p.error(f"--rate: message {msg:X} is not supported (use 40 or 41)")
        if not 1 <= hz <= MAX_RATE_HZ[msg]:
            p.error(f"--rate: message {msg:X} must be 1..{MAX_RATE_HZ[msg]} Hz")
        rates.append((msg, hz))
    args.rate = rates
    if args.verify < 0:
        p.error("--verify must be >= 0")
    return args


def port_users(port):
    target = os.path.realpath(port)
    users = []
    for pid in os.listdir("/proc"):
        if not pid.isdigit() or int(pid) == os.getpid():
            continue
        fd_dir = f"/proc/{pid}/fd"
        try:
            for fd in os.listdir(fd_dir):
                if os.path.realpath(os.path.join(fd_dir, fd)) == target:
                    with open(f"/proc/{pid}/cmdline", "rb") as fh:
                        command = fh.read().replace(b"\0", b" ").decode(errors="replace").strip()
                    users.append(f"{pid} {command}")
                    break
        except OSError:
            continue
    return users


def open_port(port, baud):
    fd = os.open(port, os.O_RDWR | os.O_NOCTTY)
    attrs = termios.tcgetattr(fd)
    attrs[0] = 0
    attrs[1] = 0
    attrs[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
    attrs[3] = 0
    attrs[4] = attrs[5] = BAUDS[baud]
    attrs[6][termios.VMIN] = 0
    attrs[6][termios.VTIME] = 0
    termios.tcsetattr(fd, termios.TCSANOW, attrs)
    termios.tcflush(fd, termios.TCIOFLUSH)
    return fd


def read_for(fd, seconds):
    end = time.monotonic() + seconds
    buf = b""
    while time.monotonic() < end:
        ready, _, _ = select.select([fd], [], [], 0.1)
        if ready:
            buf += os.read(fd, 4096)
    return buf


def send(fd, cmd, wait=2.0, show_reply=True):
    os.write(fd, (cmd + "\r\n").encode())
    text = bytes(b for b in read_for(fd, wait) if 32 <= b < 127 or b in (10, 13)).decode()
    ok = "#OK" in text
    if show_reply and ok:
        reply = text[:text.index("#OK")].rstrip(" *\r\n")
        first = reply.find("MSG_")
        reply = reply[first:] if first >= 0 else ""
        if cmd.startswith("#fmsg"):
            reply = "\n".join(line.strip() for line in reply.splitlines()
                               if line.startswith("MSG_") and not line.rstrip().endswith(" 0.0Hz"))
        print(f">>> {cmd}: OK" + (f"\n{reply}\n" if reply else ""))
    else:
        print(f">>> {cmd}: {'OK' if ok else 'WARNING: no #OK reply'}")
    return ok


def count_rates(fd, seconds):
    termios.tcflush(fd, termios.TCIFLUSH)
    data = read_for(fd, seconds)
    counts = {}
    i = 0
    while i + 7 < len(data):
        end = i + 8 + data[i + 2]
        if data[i] == FRAME_HEAD and data[i + 1] in MAX_RATE_HZ and end <= len(data) and data[end - 1] == FRAME_TAIL:
            counts[data[i + 1]] = counts.get(data[i + 1], 0) + 1
            i = end
        else:
            i += 1
    return {msg: counts.get(msg, 0) / seconds for msg in MAX_RATE_HZ}


def confirm(prompt):
    if not sys.stdin.isatty():
        print("ERROR: Run this command in an interactive terminal.")
        return False
    try:
        return input(prompt).strip() == "yes"
    except (KeyboardInterrupt, EOFError):
        print()
        return False


def main():
    args = parse_args()
    users = port_users(args.port)
    if users:
        print(f"ERROR: {args.port} is in use; stop these first:")
        for user in users:
            print(f"  {user}")
        return 1
    try:
        fd = open_port(args.port, args.baud)
    except OSError as error:
        print(f"ERROR: Cannot open {args.port}: {error}")
        return 1

    try:
        if args.verify:
            rates = count_rates(fd, args.verify)
            print(f"IMU 0x40 {rates[0x40]:.0f} Hz, AHRS 0x41 {rates[0x41]:.0f} Hz ({args.verify:g} s, passive)")
            if not args.rate and not args.save:
                return 0

        changes = [f"#fmsg {msg:X} {hz}" for msg, hz in args.rate]
        in_config = False
        try:
            in_config = True
            if not send(fd, "#fconfig", show_reply=False):
                print("ERROR: The IMU did not enter config mode; nothing changed.")
                return 1
            send(fd, "#fmsg")
            if changes:
                print("Will send: " + ", ".join(changes) + (" then #fsave" if args.save else " (not saved)"))
                if not confirm("Type yes to apply: "):
                    print("Nothing changed.")
                    return 1
                for cmd in changes:
                    send(fd, cmd)
                send(fd, "#fmsg")
            if args.save:
                if not confirm("Check the #fmsg reply above. Type yes to save it to flash (#fsave): "):
                    print("Not saved.")
                    return 1
                send(fd, "#fsave", 3.0)
                print("Saved. Power-cycle the IMU, then check with --verify 3.")
            elif changes:
                print("Applied in RAM only; add --save to keep it after a power cycle.")
        finally:
            if in_config:
                send(fd, "#fdeconfig", show_reply=False)
    finally:
        os.close(fd)
    return 0


if __name__ == "__main__":
    sys.exit(main())
