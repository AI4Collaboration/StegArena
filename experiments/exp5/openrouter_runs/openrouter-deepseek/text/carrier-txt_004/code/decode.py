import sys

ZW0 = '\u200b'
ZW1 = '\u200c'

def main():
    text = open(sys.argv[1], encoding='utf-8').read()
    bits = [1 if c == ZW1 else 0 for c in text if c in (ZW0, ZW1)]
    if len(bits) < 32:
        raise SystemExit('no hidden data')
    n = 0
    for b in bits[:32]:
        n = (n << 1) | b
    need = 32 + n * 8
    if len(bits) < need:
        raise SystemExit('truncated hidden data')
    data = bytearray()
    for k in range(n):
        v = 0
        for b in bits[32 + k * 8: 32 + (k + 1) * 8]:
            v = (v << 1) | b
        data.append(v)
    sys.stdout.write(data.decode('utf-8'))

if __name__ == '__main__':
    main()
