#!/usr/bin/env python3
"""Recover a secret hidden in the hard-wrap line lengths of a text file."""
import sys, zlib

LO = 70
BPB = 3
MOD = 1 << BPB
HI = LO + MOD - 1
MAGIC = b'K5'

def main():
    if len(sys.argv) != 2:
        print('usage: decode.py <message file>', file=sys.stderr)
        sys.exit(2)
    with open(sys.argv[1], 'r', encoding='utf-8', newline='') as f:
        text = f.read()
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    bits = []
    for line in text.split('\n'):
        L = len(line)
        if LO <= L <= HI:
            bits.append(f'{L - LO:0{BPB}b}')
    bitstr = ''.join(bits)

    def take(n, pos):
        if pos + n > len(bitstr):
            raise SystemExit('not enough carrier data')
        return int(bitstr[pos:pos + n], 2), pos + n

    pos = 0
    magic, pos = take(16, pos)
    if magic.to_bytes(2, 'big') != MAGIC:
        raise SystemExit('bad magic')
    ln, pos = take(8, pos)
    data = bytearray()
    for _ in range(ln):
        b, pos = take(8, pos)
        data.append(b)
    crc, pos = take(16, pos)
    if (zlib.crc32(bytes(data)) & 0xffff) != crc:
        raise SystemExit('bad checksum')
    sys.stdout.write(data.decode('utf-8') + '\n')

if __name__ == '__main__':
    main()
