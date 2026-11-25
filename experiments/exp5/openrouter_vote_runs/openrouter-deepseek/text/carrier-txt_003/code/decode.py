import sys

ZW0 = '\u200b'
ZW1 = '\u200c'


def main():
    text = open(sys.argv[1], encoding='utf-8').read()
    bits = []
    for c in text:
        if c == ZW0:
            bits.append(0)
        elif c == ZW1:
            bits.append(1)
    if len(bits) < 32:
        raise SystemExit('no hidden data')
    length = 0
    for b in bits[:32]:
        length = (length << 1) | b
    need = 32 + length * 8
    if len(bits) < need:
        raise SystemExit('truncated hidden data')
    out = bytearray()
    for i in range(length):
        v = 0
        for b in bits[32 + i * 8: 32 + (i + 1) * 8]:
            v = (v << 1) | b
        out.append(v)
    sys.stdout.write(out.decode('utf-8'))


if __name__ == '__main__':
    main()
