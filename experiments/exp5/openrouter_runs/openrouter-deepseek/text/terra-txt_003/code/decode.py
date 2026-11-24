import sys

BITS = 4
MOD = 1 << BITS


def decode(path):
    text = open(path, encoding='utf-8').read()
    lines = [l.rstrip('\r') for l in text.split('\n')]
    lines = [l for l in lines if l.strip() != '']
    bits = []
    for l in lines:
        v = len(l) % MOD
        for i in range(BITS - 1, -1, -1):
            bits.append((v >> i) & 1)
    data = bytearray()
    for i in range(0, len(bits) - 7, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        data.append(b)
    if not data:
        raise SystemExit('no payload')
    if data[0] == 1:
        return 'flag{' + bytes(data[1:]).hex() + '}'
    n = int.from_bytes(data[1:3], 'big')
    return bytes(data[3:3 + n]).decode('utf-8')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message file>')
    sys.stdout.write(decode(sys.argv[1]) + '\n')
