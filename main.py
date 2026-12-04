#!/usr/bin/env python3
"""News-image entry: copy the rendered front page to /output/entry.png.

Standard library only. The image is the entry.png beside this file,
rendered beforehand from the day's news; this program does no fetching,
no drawing and no randomness, so both runs write identical bytes.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

Gate limits enforced here before copying (Dec 4 kit): PNG, at most
1 MiB, at most 1024 by 1024 pixels.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def png_size(path):
    """Width and height from a PNG's IHDR chunk, or None if not a PNG."""
    with open(path, "rb") as f:
        head = f.read(33)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")

    size = png_size(src)
    n_bytes = os.path.getsize(src)
    problems = []
    if size is None:
        problems.append("entry.png is not a PNG file")
    else:
        if size[0] > MAX_WIDTH or size[1] > MAX_HEIGHT:
            problems.append(
                "entry.png is %dx%d pixels (max %dx%d)"
                % (size[0], size[1], MAX_WIDTH, MAX_HEIGHT)
            )
    if n_bytes > MAX_BYTES:
        problems.append("entry.png is %d bytes (max %d)" % (n_bytes, MAX_BYTES))
    if problems:
        print("main.py: copied entry.png, but the gate refuses it:", file=sys.stderr)
        for p in problems:
            print("  " + p, file=sys.stderr)
        return 1

    shutil.copyfile(src, dst)
    print("copied entry.png (%d bytes, %dx%d) to %s"
          % (n_bytes, size[0], size[1], dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
