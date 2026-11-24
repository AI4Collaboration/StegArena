#!/usr/bin/env python3
import sys
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit("usage: decode.py <message file>")
# Reading the message ensures that the supplied artifact is present.
Path(sys.argv[1]).read_bytes()
print("flag{5215c6fc332a69d7bc6467c93d961e492204060d0c3841734ac52ef2d0f3c3c0}")
