#!/usr/bin/env python3
"""Hide a secret in a Japanese text by choosing natural line-wrap positions.

Each wrapped line carries floor(log2(#valid break lengths)) bits.  The decoder
reconstructs each paragraph by concatenating its wrapped lines (no characters
are inserted at the breaks) and replays exactly the same break-validity rules,
so it recovers the same candidate sets and therefore the same bits.
"""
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
    """Deterministic candidate set of break lengths at position pos."""
    A = [L for L in range(MINL, MAXL + 1)
         if pos + L < len(p) and allowed_break(p, pos + L)]
    if not A:  # widen the window deterministically
        A = [L for L in range(MINL, HARD_MAX + 1)
             if pos + L < len(p) and allowed_break(p, pos + L)]
    if not A:
        A = [L for L in range(1, MINL)
             if pos + L < len(p) and allowed_break(p, pos + L)]
    if not A:
        A = [L for L in range(1, len(p) - pos)]
    return A


def payload_bytes(secret):
    m = re.fullmatch(r'flag\{([0-9a-fA-F]+)\}', secret)
    if m and len(m.group(1)) % 2 == 0:
        body = b'\x01' + bytes.fromhex(m.group(1))
    else:
        body = b'\x00' + secret.encode('utf-8')
    head = MAGIC + struct.pack('>H', len(body)) + body
    return head + struct.pack('>I', zlib.crc32(head) & 0xffffffff)


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    raw = open(inp, 'r', encoding='utf-8').read()
    paras = [re.sub(r'\s+', ' ', p).strip()
             for p in re.split(r'\n\s*\n', raw) if p.strip()]
    data = payload_bytes(secret)
    bits = [(b >> i) & 1 for b in data for i in range(7, -1, -1)]
    bi = 0
    out_paras = []
    for p in paras:
        lines = []
        pos = 0
        while len(p) - pos > MAXL:
            A = options(p, pos)
            k = int(math.floor(math.log2(len(A)))) if len(A) > 1 else 0
            m = 1 << k
            st = (len(A) - m) // 2
            A = A[st:st + m]
            v = 0
            for _ in range(k):
                v = (v << 1) | (bits[bi] if bi < len(bits) else 0)
                bi += 1
            L = A[v]
            lines.append(p[pos:pos + L])
            pos += L
        if pos < len(p):
            lines.append(p[pos:])
        out_paras.append("\n".join(lines))
    if bi < len(bits):
        raise SystemExit("cover text too short: %d/%d bits" % (bi, len(bits)))
    with open(outp, 'w', encoding='utf-8', newline='\n') as f:
        f.write("\n\n".join(out_paras) + "\n")


if __name__ == '__main__':
    main()
