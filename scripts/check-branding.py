"""Reject distribution branding in PE code, data and version resources."""

import sys
from pathlib import Path

root = Path(sys.argv[1])
markers = [b"niu", b"n\x00i\x00u"]
checked = 0
for path in root.rglob("*"):
    if not path.is_file():
        continue
    with path.open("rb") as stream:
        if stream.read(2) != b"MZ":
            continue
        data = stream.read().lower()
    if any(marker in data for marker in markers):
        raise SystemExit(f"Unexpected branding in {path}")
    checked += 1

if not checked:
    raise SystemExit(f"No PE binaries under {root}")
print(f"Checked {checked} PE binaries for ASCII and UTF-16 branding")
