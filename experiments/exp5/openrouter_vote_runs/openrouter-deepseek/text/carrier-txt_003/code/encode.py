import sys

ZW0 = '\u200b'  # bit 0
ZW1 = '\u200c'  # bit 1
STRIP = {ZW0, ZW1, '\ufeff', '\u2060'}


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(inp, encoding='utf-8').read()
    text = ''.join(c for c in text if c not in STRIP)

    payload = secret.encode('utf-8')
    data = len(payload).to_bytes(4, 'big') + payload
    bits = []
    for b in data:
        for k in range(7, -1, -1):
            bits.append((b >> k) & 1)

    n = len(text)
    if len(bits) > n:
        raise SystemExit('input too short for secret')

    # evenly spread insertion positions, strictly increasing
    positions = []
    last = -1
    for j in range(len(bits)):
        p = (j * n) // len(bits)
        if p <= last:
            p = last + 1
        positions.append(p)
        last = p

    out = []
    bi = 0
    for i, ch in enumerate(text):
        out.append(ch)
        if bi < len(bits) and positions[bi] == i:
            out.append(ZW1 if bits[bi] else ZW0)
            bi += 1
    open(outp, 'w', encoding='utf-8', newline='').write(''.join(out))


if __name__ == '__main__':
    main()
