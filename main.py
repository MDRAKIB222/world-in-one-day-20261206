#!/usr/bin/env python3
"""Copy the pre-rendered 6 December 2026 news image (v4) to /output/entry.png.

The image is rendered ahead of time (see render.py) because the grader
environment has no Pillow; this program is stdlib-only and deterministic.
v4 carries 32 dated, sourced stories with illustrated cards and a map.
"""
import os

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
DST = "/output/entry.png"


def main() -> None:
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    with open(SRC, "rb") as f:
        data = f.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "entry.png is not a PNG"
    assert len(data) <= 1048576, "entry.png exceeds 1 MiB"
    with open(DST, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
