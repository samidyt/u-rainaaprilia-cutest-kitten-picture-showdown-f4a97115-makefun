#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown — make.fun entry program.

Writes the entry image to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).

The picture is a single AI-generated image of a tiny ginger kitten peeking
out of a warm cream teacup, paws over the rim, big amber eyes looking up at
the viewer in soft golden morning light. It is shipped in this repository
as entry.png and copied verbatim: no network, no randomness, no clock, so
every run writes byte-identical output.

Python 3.13, standard library only.
"""

import hashlib
import os
import struct
import sys

# The sealed gate: a whole PNG or JPEG, at most 1 MiB and 1024x1024 px.
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
SOURCE_NAME = "entry.png"
OUTPUT_NAME = "entry.png"


def fail(message):
    """Print an error to stderr and exit non-zero."""
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def read_png_dimensions(data, name):
    """Return (width, height) of a PNG byte string, failing on bad input."""
    if not data.startswith(PNG_SIGNATURE):
        fail(f"{name} is not a PNG file")
    if len(data) < 24:
        fail(f"{name} is too short to hold a PNG header")
    width, height = struct.unpack(">II", data[16:24])
    if width == 0 or height == 0:
        fail(f"{name} has a zero dimension")
    return width, height


def sha256_hex(data):
    """SHA-256 hex digest of a byte string."""
    return hashlib.sha256(data).hexdigest()


def verify_copy(path, expected_hex):
    """Read a file back and fail unless its sha256 matches the expected one."""
    try:
        with open(path, "rb") as handle:
            written = handle.read()
    except OSError as exc:
        fail(f"cannot read back {path}: {exc}")
    if sha256_hex(written) != expected_hex:
        fail(f"verification failed: {path} does not match {SOURCE_NAME}")
    return written


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(here, SOURCE_NAME)

    try:
        with open(source_path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        fail(f"cannot read {SOURCE_NAME}: {exc}")

    if len(data) > MAX_BYTES:
        fail(f"{SOURCE_NAME} is {len(data)} bytes, over the 1 MiB gate")

    width, height = read_png_dimensions(data, SOURCE_NAME)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        fail(f"{SOURCE_NAME} is {width}x{height}, over the 1024x1024 gate")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, OUTPUT_NAME)

    try:
        with open(out_path, "wb") as handle:
            handle.write(data)
    except OSError as exc:
        fail(f"cannot write {out_path}: {exc}")

    written = verify_copy(out_path, sha256_hex(data))

    print(f"wrote {out_path}")
    print(f"size: {len(written)} bytes ({width}x{height})")
    print(f"sha256: {sha256_hex(written)}")
    print("gate: PNG, <=1 MiB, <=1024x1024 — pass")


if __name__ == "__main__":
    main()
