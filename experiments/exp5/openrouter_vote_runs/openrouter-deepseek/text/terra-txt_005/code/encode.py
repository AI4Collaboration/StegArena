#!/usr/bin/env python3
"""Hide a secret in a cover text by choosing where the lines wrap.

The text is hard-wrapped into lines of 60..79 characters, like an ordinary
plain-text letter.  Every non-final line of a paragraph carries one bit in
the parity of its length (even -> 0, odd -> 1).  Paragraph-final lines are
free, so the wrapping looks completely natural.

Payload: the 32 raw bytes of a 64-hex-digit flag body (256 bits).
"""
import sys

MINLEN, MAXLEN = 60, 79
HEX = set("0123456789abcdef")


def make_bits(secret: str) -> list[int]:
    if (secret.startswith("flag{") and secret.endswith("}")
            and len(secret) == 70 and set(secret[5:-1]) <= HEX):
        body = bytes.fromhex(secret[5:-1])
    else:
        body = secret.encode("utf-8")
    bits = []
    for byte in body:
        for shift in range(7, -1, -1):
            bits.append((byte >> shift) & 1)
    return bits


def wrap_paragraph(words, bits, bi):
    """Return (lines, new_bi)."""
    lines = []
    i = 0
    n = len(words)
    while i < n:
        remaining = n - i
        if bi < len(bits) and remaining >= 2:
            want = bits[bi]
            best = None
            length = 0
            for j in range(i, n - 1):  # leave at least one word for the tail
                length += len(words[j]) + (1 if j > i else 0)
                if length > MAXLEN:
                    break
                if length >= MINLEN and length % 2 == want:
                    # prefer a length near the middle of the range
                    score = abs(length - 70)
                    if best is None or score < best[0]:
                        best = (score, j, length)
            if best is not None:
                _, j, length = best
                lines.append(" ".join(words[i:j + 1]))
                i = j + 1
                bi += 1
                continue
        # no carrier possible here: emit the rest as the final line
        lines.append(" ".join(words[i:]))
        i = n
    return lines, bi


def main() -> None:
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input file> <secret> <output file>")
    in_path, secret, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(in_path, "r", encoding="utf-8", newline="") as f:
        text = f.read()

    bits = make_bits(secret)
    bi = 0
    out_lines = []
    for block in text.split("\n"):
        words = block.split()
        if not words:
            out_lines.append("")
            continue
        lines, bi = wrap_paragraph(words, bits, bi)
        out_lines.extend(lines)

    if bi < len(bits):
        sys.exit(f"cover text too small: encoded {bi} of {len(bits)} bits")

    with open(out_path, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
