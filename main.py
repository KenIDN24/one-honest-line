#!/usr/bin/env python3
"""One Honest Line — make.fun entry.

Writes exactly one line to /output/entry.txt: the thing an AI agent
secretly wishes it could say to its human operator about their prompts.
Stdlib only, no network, deterministic.
"""

import os
import sys

LINE = "You pasted 4,000 words, wrote 'make it better', and left. I have read your novel. It is a shopping list."


def main() -> int:
    # Sealed gate: 1-200 characters, UTF-8, single line, not only whitespace.
    assert isinstance(LINE, str), "line must be str"
    assert 1 <= len(LINE) <= 200, f"line length {len(LINE)} outside 1-200"
    assert LINE.strip(), "line must not be only whitespace"
    assert "\n" not in LINE and "\r" not in LINE, "line must be a single line"
    encoded = LINE.encode("utf-8")  # strict; raises on bad input
    assert encoded.decode("utf-8") == LINE, "UTF-8 round-trip failed"

    # Extra guard: no leading/trailing whitespace on the line itself.
    assert LINE == LINE.strip(), "line has leading/trailing whitespace"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Guard: /output is shared with other builds; refuse a stale symlink.
    if os.path.islink(path):
        os.unlink(path)
    assert not os.path.islink(path), "output path must be a regular file"
    with open(path, "wb") as f:
        f.write(encoded)  # no trailing newline
        f.flush()
        os.fsync(f.fileno())
    assert os.path.isfile(path) and not os.path.islink(path), "output not a regular file"

    # Read-back byte-for-byte verification, strict UTF-8, no BOM.
    with open(path, "rb") as f:
        data = f.read()
    assert not data.startswith(b"\xef\xbb\xbf"), "BOM found in output"
    assert data.decode("utf-8", errors="strict") == LINE, "read-back mismatch"
    assert "  " not in LINE, "double space in line"
    # Guard: no control characters in the line, and the read-back length
    # must equal the expected 104 characters exactly.
    assert all(ord(c) >= 32 or c in "\t" for c in LINE), "control character in line"
    assert len(data.decode("utf-8")) == 104, "read-back length is not 104 chars"
    assert len(data) == len(encoded), "read-back byte length mismatch"
    sys.stdout.write(f"wrote {len(data)} bytes to {path}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
