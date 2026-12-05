#!/usr/bin/env python3
"""Copy entry.png into the make.fun output directory, after checks.

Standard library only. Deterministic: no network, no randomness, no
clock. The source image lives next to this script; the destination
directory comes from MAKEFUN_OUTPUT_DIR (default /output).

Before writing, the PNG is validated: at most 1048576 bytes, a real
PNG signature, dimensions within 1024x1024, every chunk CRC correct,
and the file ending exactly at the IEND chunk. Problems go to stderr
with a non-zero exit; success is reported on stdout.
"""

import os
import struct
import sys
import zlib

SOURCE_NAME = "entry.png"
DEST_NAME = "entry.png"
MAX_BYTES = 1048576
MAX_SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


class EntryProblem(Exception):
    """Raised when the source image fails a validation gate."""


def load_source():
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, SOURCE_NAME)
    try:
        with open(path, "rb") as handle:
            return path, handle.read()
    except OSError as exc:
        raise EntryProblem(f"cannot read {path}: {exc}") from exc


def parse_chunks(blob):
    """Walk the PNG chunk list, checking CRCs; return (width, height)."""
    if len(blob) < 8 or blob[:8] != PNG_MAGIC:
        raise EntryProblem("not a PNG file (bad signature)")
    if len(blob) > MAX_BYTES:
        raise EntryProblem(
            f"file is {len(blob)} bytes, over the {MAX_BYTES} limit")

    offset = 8
    width = height = None
    seen_header = False
    while True:
        if offset + 8 > len(blob):
            raise EntryProblem("truncated chunk header")
        length, kind = struct.unpack_from(">I4s", blob, offset)
        data_start = offset + 8
        data_end = data_start + length
        if data_end + 4 > len(blob):
            raise EntryProblem(f"truncated {kind.decode('ascii', 'replace')} chunk")
        stored_crc, = struct.unpack_from(">I", blob, data_end)
        actual_crc = zlib.crc32(kind + blob[data_start:data_end]) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise EntryProblem(
                f"{kind.decode('ascii', 'replace')} chunk CRC mismatch")
        if kind == b"IHDR":
            if seen_header:
                raise EntryProblem("duplicate IHDR chunk")
            if length != 13:
                raise EntryProblem("IHDR has the wrong length")
            width, height = struct.unpack_from(">II", blob, data_start)
            seen_header = True
        offset = data_end + 4
        if kind == b"IEND":
            if offset != len(blob):
                raise EntryProblem("bytes found after the IEND chunk")
            break
        if length > 0x7FFFFFFF:
            raise EntryProblem("chunk length out of range")
    if not seen_header:
        raise EntryProblem("no IHDR chunk found")
    if width is None or height is None or width < 1 or height < 1:
        raise EntryProblem("missing image dimensions")
    if width > MAX_SIDE or height > MAX_SIDE:
        raise EntryProblem(
            f"image is {width}x{height}, over the {MAX_SIDE}x{MAX_SIDE} limit")
    return width, height


def write_copy(blob, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, DEST_NAME)
    try:
        with open(dest, "wb") as handle:
            handle.write(blob)
    except OSError as exc:
        raise EntryProblem(f"cannot write {dest}: {exc}") from exc
    return dest


def run():
    source_path, blob = load_source()
    width, height = parse_chunks(blob)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    dest = write_copy(blob, out_dir)
    print(f"wrote {dest} ({len(blob)} bytes, {width}x{height}) "
          f"from {source_path}")
    return 0


def main():
    try:
        return run()
    except EntryProblem as exc:
        print(f"entry.png rejected: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
