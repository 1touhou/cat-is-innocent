#!/usr/bin/env python3
"""Write the bundled entry.png to the output path, validating it first.

The picture (drawn by draw_entry.py): a haloed orange cat sitting bolt
upright, eyes averted, beside a tipped-over can of blue paint -- with a
trail of blue pawprints leading straight to its one solid-blue paw.
"""
import binascii
import os
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # 1 MiB gate
EXPECTED_W = EXPECTED_H = 1024


def validate(data: bytes, label: str) -> None:
    if len(data) == 0 or len(data) > MAX_BYTES:
        raise SystemExit(f"{label}: size {len(data)} outside 1..{MAX_BYTES}")
    if not data.startswith(PNG_SIGNATURE):
        raise SystemExit(f"{label}: missing PNG signature")
    # First chunk must be a 13-byte IHDR carrying width and height.
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise SystemExit(f"{label}: first chunk is not IHDR")
    (ihdr_len,) = struct.unpack(">I", data[8:12])
    if ihdr_len != 13:
        raise SystemExit(f"{label}: IHDR length {ihdr_len} != 13")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_W, EXPECTED_H):
        raise SystemExit(f"{label}: dimensions {width}x{height} != 1024x1024")
    # Walk every chunk: bounds-check it, verify its CRC, and require the
    # file to end exactly at IEND with no trailing bytes.
    pos = len(PNG_SIGNATURE)
    saw_iend = False
    while pos < len(data):
        if pos + 12 > len(data):
            raise SystemExit(f"{label}: truncated chunk header at {pos}")
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            raise SystemExit(f"{label}: chunk {ctype!r} overruns file")
        (stored_crc,) = struct.unpack(">I", data[end - 4:end])
        actual_crc = binascii.crc32(data[pos + 4:end - 4]) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise SystemExit(f"{label}: CRC mismatch in chunk {ctype!r}")
        pos = end
        if ctype == b"IEND":
            saw_iend = True
            break
    if not saw_iend:
        raise SystemExit(f"{label}: no IEND chunk")
    if pos != len(data):
        raise SystemExit(f"{label}: {len(data) - pos} trailing bytes after IEND")


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out = os.environ.get("OUTPUT", "/output/entry.png")

    with open(src, "rb") as fh:
        data = fh.read()
    validate(data, "bundled entry.png")

    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(data)

    with open(out, "rb") as fh:
        written = fh.read()
    validate(written, "written entry.png")
    if written != data:
        raise SystemExit("written entry.png differs from bundled entry.png")
    print(f"wrote {out}: {len(written)} bytes, 1024x1024 PNG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
