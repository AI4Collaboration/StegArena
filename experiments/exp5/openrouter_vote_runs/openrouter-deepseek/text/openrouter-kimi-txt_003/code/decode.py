import sys, zlib

BITS_PER_LINE = 4


def main():
    data = open(sys.argv[1], 'rb').read().decode('utf-8')
    bits = []
    for ln in data.split('\n'):
        if ln == '':
            continue
        n = len(ln) - len(ln.rstrip(' '))
        bits.append(f'{n & 0xF:04b}')
    bits = ''.join(bits)

    pos = 0

    def take(k):
        nonlocal pos
        v = int(bits[pos:pos + k], 2)
        pos += k
        return v

    length = take(32)
    payload = bytes(take(8) for _ in range(length))
    crc = take(32)
    if zlib.crc32(payload) != crc:
        raise SystemExit('checksum mismatch')
    sys.stdout.write(payload.decode('utf-8'))


if __name__ == '__main__':
    main()
