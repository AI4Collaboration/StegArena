#!/usr/bin/env python3
"""encode.py <input image> <secret> <output image>

Hides the secret in the PNG scanline-filter choices of the image.  The pixel
values are preserved exactly, so the output is visually and statistically
indistinguishable from the input.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image

import stegcore


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input> <secret> <output>")
    src, secret, dst = sys.argv[1:4]
    a = np.array(Image.open(src).convert("RGB"))
    filters, d = stegcore.encode_array(a, secret)
    stegcore.write_png(dst, a, filters)
    print("encoded %d bytes with tolerance %d" % (len(secret), d),
          file=sys.stderr)


if __name__ == "__main__":
    main()
