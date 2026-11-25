#!/usr/bin/env python3
"""Encode a secret into a text file using trailing-space steganography.

The cover text is re-wrapped into lines.  Each output line carries three bits
of the payload in the number (0..7) of trailing space characters.  Trailing
spaces are invisible in normal text rendering and are ignored by most text
consumers, while the decoder can recover them exactly.
"""
import sys

MAGIC = b"STG1"
BITS_PER_LINE = 3


def wrap_paragraph(par: str, width: int):
    words = par.split()
    if not words:
        return [""]
    lines = []
    cur = words[0]
    for w in words[1:]:
        if len(cur) + 1 + len(w) <= width:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(inp, "r", encoding="utf-8") as f:
        text = f.read()
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Build cover lines: preserve paragraph breaks, wrap long paragraphs.
    cover = []
    for par in text.split("\n"):
        par = par.rstrip()
        if par == "":
            cover.append("")
        else:
            cover.extend(wrap_paragraph(par, 78))

    payload = MAGIC + len(secret.encode("utf-8")).to_bytes(4, "big") + secret.encode("utf-8")
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)

    needed = (len(bits) + BITS_PER_LINE - 1) // BITS_PER_LINE
    # If there are not enough lines, wrap more tightly.
    width = 78
    while len(cover) < needed and width > 20:
        width -= 4
        cover = []
        for par in text.split("\n"):
            par = par.rstrip()
            if par == "":
                cover.append("")
            else:
                cover.extend(wrap_paragraph(par, width))
    if len(cover) < needed:
        # Add blank lines at the end as a last resort (still normal text).
        cover.extend([""] * (needed - len(cover)))

    out_lines = []
    pos = 0
    for line in cover:
        val = 0
        for _ in range(BITS_PER_LINE):
            bit = bits[pos] if pos < len(bits) else 0
            val = (val << 1) | bit
            pos += 1
        out_lines.append(line.rstrip() + (" " * val))
    with open(outp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
