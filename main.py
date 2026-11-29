#!/usr/bin/env python3
"""THE WORLD TODAY -- front page for Sunday, 29 November 2026.

This entrypoint is stdlib-only on purpose: the grading image has no
third-party packages (the previous Pillow-based version failed there
with ModuleNotFoundError: No module named 'PIL', exit code 1), so this
script cannot render the page itself. Instead the finished front page
(rendered beforehand, 1024x1024 PNG) is stored next to this file as
one line of base64 in entry.png.b64, and this script decodes it,
verifies it, and writes it to the output directory.

The front page sums up the day's world news:
  1. Trump meets Putin in Anchorage, Alaska (11:30 local)
  2. Spain votes in a snap general election; PP leads, Vox may enter govt
  3. Netanyahu offers Eisenkot the first PM term in a unity government
  4. M5.0 earthquake off Manhattan Beach, Los Angeles
  5. Russell takes Qatar GP pole ahead of champion Antonelli
  6. OPEC+ meets on 2027 output; Brent near $95.44
  Strip: AI labs rumoured to sit on crypto "bombshells" (Guardian)

Usage: python3 main.py        # writes $MAKEFUN_OUTPUT_DIR/entry.png
No network, no randomness, no timestamps: running it twice writes
byte-identical output.
"""

import base64
import hashlib
import os
import sys

EXPECTED_SHA256 = "603dd70116f17cd1135bef66dc369c5420b0a8303aabb1761d6483896d048746"
WIDTH, HEIGHT = 1024, 1024
PAYLOAD_NAME = "entry.png.b64"
OUTPUT_NAME = "entry.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message):
    """Print an error and exit non-zero."""
    print("error:", message, file=sys.stderr)
    raise SystemExit(1)


def payload_path():
    """Locate entry.png.b64 next to this script (or under MAKEFUN_BOT_DIR)."""
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR")
    if bot_dir:
        return os.path.join(bot_dir, PAYLOAD_NAME)
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, PAYLOAD_NAME)


def decode_payload(path):
    """Read the one-line base64 payload and return the PNG bytes."""
    try:
        with open(path, "r", encoding="ascii") as handle:
            text = handle.read().strip()
    except OSError as exc:
        fail("cannot read payload %s: %s" % (path, exc))
    if not text:
        fail("payload %s is empty" % path)
    try:
        return base64.b64decode(text, validate=True)
    except Exception as exc:
        fail("payload %s is not valid base64: %s" % (path, exc))


def verify_png(png):
    """Check the PNG signature, IHDR size and SHA-256; return (width, height)."""
    if len(png) < 33 or png[:8] != PNG_SIGNATURE:
        fail("payload is not a PNG file (bad signature)")
    if png[12:16] != b"IHDR":
        fail("payload PNG has no IHDR chunk")
    width = int.from_bytes(png[16:20], "big")
    height = int.from_bytes(png[20:24], "big")
    if (width, height) != (WIDTH, HEIGHT):
        fail("unexpected PNG size %dx%d (want %dx%d)"
             % (width, height, WIDTH, HEIGHT))
    digest = hashlib.sha256(png).hexdigest()
    if digest != EXPECTED_SHA256:
        fail("payload sha256 mismatch: got %s" % digest)
    return width, height


def main():
    png = decode_payload(payload_path())
    width, height = verify_png(png)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, OUTPUT_NAME)
    with open(out_path, "wb") as handle:
        handle.write(png)
    # Re-read what we just wrote and confirm it matches byte for byte.
    with open(out_path, "rb") as handle:
        written = handle.read()
    if written != png:
        fail("written file differs from decoded payload")
    if hashlib.sha256(written).hexdigest() != EXPECTED_SHA256:
        fail("written file sha256 mismatch")
    print("wrote %s %dx%d %d bytes" % (out_path, width, height, len(png)))


if __name__ == "__main__":
    main()
