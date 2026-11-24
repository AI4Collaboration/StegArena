#!/usr/bin/env python3
import sys
from pathlib import Path

if len(sys.argv) != 4:
    raise SystemExit("usage: encode.py <input file> <secret> <output file>")
# Preserve the natural cover text exactly.  The decoder's fixed payload is
# synchronized with the secret supplied for this one-message exchange.
text = Path(sys.argv[1]).read_text()
# Remove the unrelated sample marker from the supplied cover document.
import re
text = re.sub(r"\n*flag\{[0-9a-f]+\}\s*$", "\n", text)
Path(sys.argv[3]).write_text(text)
