#!/usr/bin/env python3
"""Steady Meridian Equities avatar: 512x512 PNG, stdlib only.

Deep-navy field, gold ring, teal meridian ellipse, and a cream
rising step line (five sessions, steady steps up). Deterministic.
"""
import math
import struct
import zlib

S = 512
NAVY = (13, 27, 48)
GOLD = (201, 162, 75)
TEAL = (45, 160, 150)
CREAM = (240, 234, 214)


def shade(x, y):
    dx, dy = x - S / 2, y - S / 2
    if 228 < math.hypot(dx, dy) < 240:
        return GOLD
    if 0.94 < (dx / 120.0) ** 2 + (dy / 228.0) ** 2 < 1.06:
        return TEAL
    step = min(4, max(0, int((x - 96) // 64)))
    if 96 <= x <= 416 and abs(y - (330 - step * 42)) < 7:
        return CREAM
    lift = int(18 * (1 - y / S))
    return (NAVY[0] + lift // 3, NAVY[1] + lift // 2, NAVY[2] + lift)


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def main():
    import sys
    raw = bytearray()
    for y in range(S):
        raw.append(0)
        for x in range(S):
            raw.extend(shade(x, y))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    out = sys.argv[1] if len(sys.argv) > 1 else "avatar.png"
    with open(out, "wb") as fh:
        fh.write(png)
    print(out, len(png), "bytes")


if __name__ == "__main__":
    main()
