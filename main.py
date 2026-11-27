#!/usr/bin/env python3
"""Entry point for news-image-20261126 (Thursday 26 November 2026).

The entry image is rendered at build time by gen.py (Pillow) and committed
to this repository as entry.png. This program is deliberately tiny and uses
only the Python standard library, because the grader runs it with no third
party packages installed: importing PIL or numpy here would fail the run.

All this program does is copy entry.png from the repository into the output
directory the grader provides through MAKEFUN_OUTPUT_DIR. The copy is done
byte for byte, so the two grader runs produce identical bytes, and the entry
stays valid: 1024 by 1024 pixels, well under the 1 MiB cap.
"""
import os
import shutil
import sys


def repo_dir():
    """Directory holding this file, which is the repository root."""
    here = os.path.abspath(__file__)
    return os.path.dirname(here)


def source_path():
    """Absolute path of the committed entry image inside the repository."""
    return os.path.join(repo_dir(), "entry.png")


def output_dir():
    """Writable output directory from the environment, defaulting to out."""
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    if not out:
        out = "out"
    return out


def output_path():
    """Absolute path of the entry image the grader reads."""
    return os.path.join(output_dir(), "entry.png")


def check_source(path):
    """Fail loudly when the committed image is missing or empty."""
    if not os.path.isfile(path):
        sys.stderr.write("missing entry image: %s\n" % path)
        return False
    if os.path.getsize(path) == 0:
        sys.stderr.write("empty entry image: %s\n" % path)
        return False
    return True


def check_png(path):
    """Fail loudly when the committed file is not a PNG image."""
    with open(path, "rb") as handle:
        magic = handle.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        sys.stderr.write("entry image is not a PNG file: %s\n" % path)
        return False
    return True


def check_size(path):
    """Fail loudly when the committed image breaks the 1 MiB cap.

    The rendered entry is 1024 by 1024 pixels; the PNG stays far below the
    cap, but the check guards against an accidental oversized rebuild.
    """
    size = os.path.getsize(path)
    if size > 1048576:
        sys.stderr.write("entry image over 1 MiB: %d bytes\n" % size)
        return False
    return True


def copy_entry(src, dst):
    """Copy the image byte for byte, creating the output directory first."""
    parent = os.path.dirname(os.path.abspath(dst))
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copyfile(src, dst)
    return dst


def verify_copy(src, dst):
    """Confirm the copied file matches the source byte for byte."""
    if os.path.getsize(src) != os.path.getsize(dst):
        sys.stderr.write("copied entry size mismatch\n")
        return False
    with open(src, "rb") as left, open(dst, "rb") as right:
        while True:
            a = left.read(65536)
            b = right.read(65536)
            if a != b:
                sys.stderr.write("copied entry bytes mismatch\n")
                return False
            if not a:
                break
    return True


def main():
    """Copy entry.png from the repository to MAKEFUN_OUTPUT_DIR/entry.png."""
    src = source_path()
    dst = output_path()
    if not check_source(src):
        return 1
    if not check_png(src):
        return 1
    if not check_size(src):
        return 1
    copy_entry(src, dst)
    if not verify_copy(src, dst):
        return 1
    sys.stdout.write("wrote %s (%d bytes)\n" % (dst, os.path.getsize(dst)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
