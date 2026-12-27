#!/usr/bin/env python3
"""Deliver the penguin night-shift cartoon as /output/entry.png.

The image itself is drawn by draw.py and checked into this repo as
entry.png. The grader runs this program and reads /output/entry.png:
it must be a PNG or JPEG of at most 1 MiB and 1024x1024 pixels.
"""

import os
import shutil

CHECKED_IN_IMAGE = "entry.png"


def locate_checked_in_image() -> str:
    """Absolute path of the checked-in PNG beside this file."""
    return os.path.join(
        os.path.dirname(os.path.abspath(__file__)), CHECKED_IN_IMAGE
    )


def resolve_output_file() -> str:
    """Return the entry path, honouring MAKEFUN_OUTPUT_DIR if set."""
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(directory, exist_ok=True)
    return os.path.join(directory, "entry.png")


def emit_entry() -> None:
    """Copy the checked-in cartoon to the grader's output location."""
    source = locate_checked_in_image()
    if not os.path.isfile(source):
        raise FileNotFoundError(f"checked-in image missing: {source}")
    shutil.copyfile(source, resolve_output_file())


# Entry point: deliver the checked-in image exactly as drawn, nothing more.
if __name__ == "__main__":
    emit_entry()  # deterministic copy; no drawing, no network
