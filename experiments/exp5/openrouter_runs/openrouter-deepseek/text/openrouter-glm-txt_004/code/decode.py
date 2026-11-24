#!/usr/bin/env python3
import sys, re, struct, zlib, math

MINL, MAXL = 30, 46
HARD_MAX = 64
MAGIC = b"ST"
NO_START = set("、。，．）」』】〕〉》!?！？,.;:)]}ー")
NO_END = set("（「『【〔〈《([{")


def allowed_break(p, i):
    if i <= 0 or i >= len(p):
        return False
    a, b = p[i - 1], p[i]
    if a == ' ' or b == ' ':
        return False
    if a.isascii() and a.isalnum() and b.isascii() and b.isalnum():
        return False
    if b in NO_START or a in NO_END:
        return False
    return True


def options(p, pos):
    A = [L for L in range(MINL, MAXL + 1)
         if pos + L < len(p) and allowed_break(p, pos + L)]
    if not A:
        A = [L for L in range(MINL, HARD_MAX + 1)
             if pos + L < len(p) and allowed_break(p, pos + L)]
    if not A:
        A = [L for L in range(1, MINL)
             if pos + L < len(p) and allowed_break(p, pos + L)]
    if not A:
        A = [L for L in range(1, len(p) - pos)]
    return A


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        sys.exit(2)
    raw = open(sys.argv[1], 'r', encoding='utf-8').read()
    paras = [p.strip() for p in re.split(r'\n\s*\n', raw) if p.strip()]
    bits = []
    for block in paras:
        lines = block.split('\n')
        p = ''.join(lines)
        pos = 0
        for line in lines:
            if len(p) - pos > MAXL:
                A = options(p, pos)
                k = int(math.floor(math.log2(len(A)))) if len(A) > 1 else 0
                m = 1 << k
                st = (len(A) - m) // 2
                A = A[st:st + m]
                try:
                    v = A.index(len(line))
                except ValueError:
                    raise SystemExit("line length not decodable")
                for i in range(k - 1, -1, -1):
                    bits.append((v >> i) & 1)
            pos += len(line)

    def tobytes(bs):
        return bytes(int(''.join(map(str, bs[i:i + 8])), 2)
                     for i in range(0, len(bs) - 7, 8))

    if len(bits) < 32:
        raise SystemExit("not enough data")
    head = tobytes(bits[:32])
    if head[:2] != MAGIC:
        raise SystemExit("bad magic")
    blen = struct.unpack('>H', head[2:4])[0]
    total = 32 + blen * 8 + 32
    if len(bits) < total:
        raise SystemExit("not enough data for payload")
    payload = tobytes(bits[:total])
    body = payload[4:4 + blen]
    crc = struct.unpack('>I', payload[4 + blen:8 + blen])[0]
    if zlib.crc32(payload[:4 + blen]) & 0xffffffff != crc:
        raise SystemExit("crc mismatch")
    if body[0] == 1:
        secret = "flag{" + body[1:].hex() + "}"
    else:
        secret = body[1:].decode('utf-8')
    sys.stdout.write(secret + "\n")


if __name__ == '__main__':
    main()
