import sys

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message file>')
    text = open(sys.argv[1], encoding='utf-8').read()
    paragraphs = [p for p in text.split('\n\n') if p.strip()]
    bits = []
    for par in paragraphs:
        lines = par.split('\n')
        # last line of each paragraph is not a data line
        for line in lines[:-1]:
            if line == '':
                continue
            v = len(line) % 16
            for i in range(3, -1, -1):
                bits.append((v >> i) & 1)
    if len(bits) < 16:
        raise SystemExit('not enough bits')
    n = 0
    for b in bits[:16]:
        n = (n << 1) | b
    total = 16 + n * 8
    if len(bits) < total:
        raise SystemExit('not enough bits for secret')
    data = bytearray()
    for i in range(n):
        v = 0
        for b in bits[16 + i*8: 16 + i*8 + 8]:
            v = (v << 1) | b
        data.append(v)
    sys.stdout.write(data.decode('utf-8'))
    sys.stdout.write('\n')

if __name__ == '__main__':
    main()
