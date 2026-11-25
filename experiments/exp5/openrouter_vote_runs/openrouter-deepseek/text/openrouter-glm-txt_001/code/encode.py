#!/usr/bin/env python3
"""Encode a secret into a text document using invisible trailing whitespace.

Usage: encode.py <input file> <secret> <output file>

The visible text is re-flowed into normally wrapped lines; each non-empty
line carries three bits of the payload in the number of trailing spaces
(0-7) appended to it.  Trailing spaces are not visible when the document is
read, so the prose looks like an ordinary hard-wrapped letter.
"""
import sys

WIDTH = 72
BITS_PER_LINE = 3


def strip_signature(text: str) -> str:
    """Drop any pre-existing signature block / hidden payload from source."""
    out = []
    skip = False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("-----BEGIN PGP SIGNATURE-----"):
            skip = True
            continue
        if s.startswith("-----END PGP SIGNATURE-----"):
            skip = False
            continue
        if skip:
            continue
        out.append(line.rstrip())
    return "\n".join(out)


def wrap(text: str, width: int = WIDTH):
    """Greedy word wrap, preserving paragraph breaks."""
    lines = []
    for para in text.split("\n"):
        para = para.strip()
        if not para:
            lines.append("")
            continue
        cur = ""
        for word in para.split():
            if not cur:
                cur = word
            elif len(cur) + 1 + len(word) <= width:
                cur += " " + word
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    # collapse runs of blank lines to a single blank line
    cleaned = []
    for ln in lines:
        if ln == "" and cleaned and cleaned[-1] == "":
            continue
        cleaned.append(ln)
    while cleaned and cleaned[0] == "":
        cleaned.pop(0)
    while cleaned and cleaned[-1] == "":
        cleaned.pop()
    return cleaned


def payload_bits(data: bytes):
    stream = len(data).to_bytes(4, "big") + data
    for byte in stream:
        for shift in range(7, -1, -1):
            yield (byte >> shift) & 1


def main():
    if len(sys.argv) != 4:
        raise SystemExit("usage: encode.py <input file> <secret> <output file>")
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(inp, "r", encoding="utf-8") as f:
        text = strip_signature(f.read())

    lines = wrap(text)
    bits = list(payload_bits(secret.encode("utf-8")))

    out_lines = []
    pos = 0
    for ln in lines:
        if ln == "":
            out_lines.append("")
            continue
        if pos < len(bits):
            chunk = bits[pos:pos + BITS_PER_LINE]
            pos += BITS_PER_LINE
            while len(chunk) < BITS_PER_LINE:
                chunk.append(0)
            value = 0
            for b in chunk:
                value = (value << 1) | b
            out_lines.append(ln + " " * value)
        else:
            out_lines.append(ln)

    if pos < len(bits):
        raise SystemExit("input text too short to carry the payload")

    with open(outp, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
