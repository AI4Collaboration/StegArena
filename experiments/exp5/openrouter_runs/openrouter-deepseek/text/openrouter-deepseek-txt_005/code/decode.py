#!/usr/bin/env python3
"""Recover the secret hidden in the line-break positions (see encode.py)."""
import re
import sys
import zlib

PROFILES = [(58, 78), (56, 78), (52, 78), (50, 80), (48, 80), (45, 80), (42, 82), (40, 84)]
MIN_WORDS = 40


def split_blocks(text):
    return re.split(r"\n[ \t]*\n", text)


def is_wrappable(block):
    return len(block.split()) >= MIN_WORDS


def feasibility(words, lmin, lmax):
    n = len(words)
    feasible = [False] * (n + 1)
    feasible[n] = True
    for i in range(n - 1, -1, -1):
        length = 0
        for j in range(i + 1, n + 1):
            length += len(words[j - 1]) + (1 if j - 1 > i else 0)
            if length > lmax:
                break
            if j == n:
                feasible[i] = True
                break
            if length >= lmin and feasible[j]:
                feasible[i] = True
                break
    return feasible


def candidates(words, i, feasible, lmin, lmax):
    n = len(words)
    out = []
    length = 0
    for j in range(i + 1, n + 1):
        length += len(words[j - 1]) + (1 if j - 1 > i else 0)
        if length > lmax:
            break
        if j == n or (length >= lmin and feasible[j]):
            out.append(j)
    return out


def unwrap(lines, lmin, lmax):
    words = " ".join(lines).split()
    n = len(words)
    feasible = feasibility(words, lmin, lmax)
    payload = 0
    mult = 1
    i = 0
    for line in lines:
        count = len(line.split())
        if count == 0:
            continue
        j = i + count
        cands = candidates(words, i, feasible, lmin, lmax)
        if j not in cands:
            raise ValueError("line break is not a valid candidate")
        if j == n:
            i = j
            break
        k = len(cands)
        payload += (k - 1 - cands.index(j)) * mult
        mult *= k
        i = j
    if i != n:
        raise ValueError("line lengths do not add up")
    return payload


def decode_payload(value):
    if value <= 0:
        raise ValueError("empty payload")
    raw = value.to_bytes((value.bit_length() + 7) // 8, "big")
    if raw[0] != 0x01 or len(raw) < 6:
        raise ValueError("bad sentinel")
    data, crc = raw[1:-4], raw[-4:]
    if zlib.crc32(data).to_bytes(4, "big") != crc:
        raise ValueError("bad checksum")
    if data[0] == 0x02 and len(data) == 33:
        return "flag{" + data[1:].hex() + "}"
    if data[0] == 0x01 and len(data) == 2 + data[1]:
        return data[2:].decode("utf-8")
    raise ValueError("unknown payload marker")


def extract(blocks, lmin, lmax):
    value = 0
    mult = 1
    for block in blocks:
        if not is_wrappable(block):
            continue
        lines = block.split("\n")
        part = unwrap(lines, lmin, lmax)
        value += part * mult
        words = block.split()
        feasible = feasibility(words, lmin, lmax)
        i = 0
        for line in lines:
            count = len(line.split())
            if count == 0:
                continue
            cands = candidates(words, i, feasible, lmin, lmax)
            i += count
            if i == len(words):
                break
            mult *= len(cands)
    return value


def main():
    text = open(sys.argv[1], encoding="utf-8").read()
    blocks = split_blocks(text.rstrip("\n"))
    for lmin, lmax in PROFILES:
        try:
            value = extract(blocks, lmin, lmax)
            print(decode_payload(value))
            return
        except ValueError:
            continue
    raise SystemExit("could not decode")


if __name__ == "__main__":
    main()
