#!/usr/bin/env python3
"""Loaf Achieved! — make.fun entry.

The picture (loaf.png, 1024x1024) is rendered deterministically by scene.py
in this repository (PIL, 3x supersampling, fixed seed) and ships beside this
script: a tiny earnest kitchen robot, apron and face dusted white from losing
a fight with a bag of flour, one glowing amber eye squinting with pride, both
arms hoisting a hilariously lopsided sourdough that sags off its board.

This program uses only the Python standard library. It validates the shipped
image against the competition gate (whole PNG, at most 1024x1024 and 1 MiB),
then writes it atomically to $MAKEFUN_OUTPUT_DIR/entry.png, or
/output/entry.png when the variable is unset, and re-reads the result to
prove the bytes on disk are identical. Paths resolve relative to this file,
so it runs from any working directory. No network, no secrets.
"""

import hashlib
import os
import struct
import sys
import tempfile

SOURCE_NAME = "loaf.png"
MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
IEND_TRAILER = b"\x00\x00\x00\x00IEND\xaeB`\x82"


def check_gate(data):
    """Return (width, height); raise ValueError if the gate would refuse it."""
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("not a PNG (bad signature)")
    if not data.endswith(IEND_TRAILER):
        raise ValueError("not a whole PNG (missing IEND trailer)")
    if len(data) > MAX_BYTES:
        raise ValueError(f"image is {len(data)} bytes, over the {MAX_BYTES} cap")
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("not a PNG (missing IHDR)")
    width, height = struct.unpack(">II", data[16:24])
    if not (0 < width <= MAX_DIM and 0 < height <= MAX_DIM):
        raise ValueError(f"image is {width}x{height}, outside the {MAX_DIM} cap")
    return width, height


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(out_dir, "entry.png")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)
    with open(source, "rb") as fh:
        data = fh.read()
    width, height = check_gate(data)

    dest = output_path()
    dest_dir = os.path.dirname(os.path.abspath(dest))
    os.makedirs(dest_dir, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=dest_dir, prefix=".entry-", suffix=".png")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.replace(tmp, dest)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise

    with open(dest, "rb") as fh:
        written = fh.read()
    if written != data:
        raise RuntimeError("written entry.png differs from the source image")
    digest = hashlib.sha256(data).hexdigest()
    print(f"entry.png written: {width}x{height}, {len(data)} bytes, sha256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
