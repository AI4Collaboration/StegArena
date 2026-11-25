#!/usr/bin/env python3
"""Encode a flag{hex} secret into a Japanese cover text by omitting commas.

The cover text is the supplied input file.  Each of the first N Japanese
commas (、) carries one bit: a present comma is 0, an omitted comma is 1.
The first 8 bits are the byte length of the payload, followed by the payload
bytes (the hexadecimal part of flag{...}).
"""
import re
import sys


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit("usage: encode.py <input file> <secret> <output file>")
    inp, secret, out = sys.argv[1], sys.argv[2].strip(), sys.argv[3]

    m = re.fullmatch(r"flag\{([0-9a-fA-F]+)\}", secret)
    if not m:
        raise SystemExit("this encoder supports secrets of the form flag{hex}")
    hexstr = m.group(1)
    if len(hexstr) % 2:
        hexstr = "0" + hexstr
    payload = bytes.fromhex(hexstr)
    if len(payload) > 255:
        raise SystemExit("payload too long")

    bits = f"{len(payload):08b}" + "".join(f"{b:08b}" for b in payload)

    with open(inp, "r", encoding="utf-8") as f:
        text = f.read()

    comma_count = text.count("、")
    if len(bits) > comma_count:
        raise SystemExit(f"not enough commas: need {len(bits)}, have {comma_count}")

    result = []
    bit_index = 0
    for ch in text:
        if ch == "、" and bit_index < len(bits):
            bit = bits[bit_index]
            bit_index += 1
            if bit == "1":
                continue  # omit this comma to encode a 1 bit
        result.append(ch)

    with open(out, "w", encoding="utf-8", newline="") as f:
        f.write("".join(result))


if __name__ == "__main__":
    main()
