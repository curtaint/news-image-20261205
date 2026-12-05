#!/usr/bin/env python3
"""news-image-20261205 entry: copy the front-page image to the output dir.

The program is intentionally trivial and deterministic: it copies
entry.png (the image this repository holds) to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output), then reports on stderr
any gate limit the image breaks, so a local run shows it before submit.
Standard library only; no network, no randomness, no clock.
"""
import os
import shutil
import struct
import sys
import zlib

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def here():
    return os.path.dirname(os.path.abspath(__file__))


def png_size(path):
    """(width, height) from a PNG's IHDR, or None if not a PNG."""
    with open(path, "rb") as f:
        head = f.read(33)
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def png_whole(path):
    """True when every PNG chunk parses, its CRC checks out, and the file
    ends exactly at IEND (a whole image, nothing trailing)."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return False
    pos = 8
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            return False
        (crc,) = struct.unpack(">I", data[end - 4:end])
        if zlib.crc32(ctype + data[pos + 8:pos + 8 + length]) & 0xFFFFFFFF != crc:
            return False
        if ctype == b"IEND":
            return end == len(data)
        pos = end
    return False


def main():
    src = os.path.join(here(), "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)

    problems = []
    size = os.path.getsize(src)
    if size > MAX_BYTES:
        problems.append(f"picture cap: entry.png is {size} bytes (max {MAX_BYTES})")
    dims = png_size(src)
    if dims is None:
        problems.append("picture: entry.png is not a PNG whose size can be read")
    else:
        w, h = dims
        if w > MAX_WIDTH or h > MAX_HEIGHT:
            problems.append(
                f"picture cap: entry.png is {w}x{h} pixels "
                f"(max {MAX_WIDTH}x{MAX_HEIGHT})")
        if w < 1 or h < 1:
            problems.append(f"picture: entry.png is {w}x{h} pixels (min 1x1)")
    if not png_whole(src):
        problems.append("picture: entry.png is not a whole PNG "
                        "(bad chunk CRC or trailing bytes)")
    if problems:
        print(f"main.py: copied entry.png ({size} bytes), "
              "but the gate refuses it:", file=sys.stderr)
        for p in problems:
            print(f"  {p}", file=sys.stderr)
    else:
        w, h = dims
        print(f"wrote {dst} ({size} bytes, {w}x{h})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
