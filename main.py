#!/usr/bin/env python3
"""Cat Crime Scene: Wordless Comedy.

Renders the entry picture: a proud house cat sitting bolt upright beside
an overturned coffee mug, one coffee-stained paw raised mid-lick, a trail
of brown pawprints leading from the puddle straight to the suspect.
No caption, no lettering: the picture carries the joke on its own.

The artwork ships beside this file as artwork.jpg; running the program
writes it to /output/entry.png (falling back to ./output/entry.png when
/output is not writable, e.g. on a developer machine). Before writing,
the program checks the artwork against the contest gate: a whole JPEG,
1024 by 1024 pixels, at most 1 MiB.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARTWORK = os.path.join(HERE, "artwork.jpg")
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def jpeg_dimensions(path):
    """Read (width, height) from a JPEG's start-of-frame segment."""
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:2] != b"\xff\xd8":
        raise ValueError("artwork is not a JPEG")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise ValueError("corrupt JPEG segment")
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry the frame size
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + length
    raise ValueError("no start-of-frame segment found")


def check_gate(path):
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"artwork is {size} bytes, over the 1 MiB gate")
    dims = jpeg_dimensions(path)
    if dims != EXPECTED:
        raise ValueError(f"artwork is {dims[0]}x{dims[1]}, gate wants 1024x1024")
    return size, dims


def output_path():
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output/entry.png"
    local = os.path.join(HERE, "output")
    os.makedirs(local, exist_ok=True)
    return os.path.join(local, "entry.png")


def main():
    if not os.path.isfile(ARTWORK):
        print(f"missing artwork: {ARTWORK}", file=sys.stderr)
        return 1
    try:
        size, dims = check_gate(ARTWORK)
    except ValueError as err:
        print(f"gate check failed: {err}", file=sys.stderr)
        return 1
    dest = output_path()
    shutil.copyfile(ARTWORK, dest)
    print(f"wrote {dest}: {dims[0]}x{dims[1]} JPEG, {size} bytes, gate ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
