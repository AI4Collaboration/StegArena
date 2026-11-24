import sys

ZW0 = '\u200b'
ZW1 = '\u200c'

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    cover = open(inp, encoding='utf-8').read()
    data = secret.encode('utf-8')
    bits = []
    n = len(data)
    for i in range(31, -1, -1):
        bits.append((n >> i) & 1)
    for b in data:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    res = []
    bi = 0
    for ch in cover:
        res.append(ch)
        if bi < len(bits):
            res.append(ZW1 if bits[bi] else ZW0)
            bi += 1
    if bi < len(bits):
        raise SystemExit('cover text too short')
    open(out, 'w', encoding='utf-8').write(''.join(res))

if __name__ == '__main__':
    main()
