#!/usr/bin/env python3
"""Decoder for the block-parity audio steganography scheme."""
import sys, wave, array, zlib, struct

BLOCK = 512
REPEAT = 3


def read_samples(path):
    w = wave.open(path, 'rb')
    data = w.readframes(w.getnframes())
    w.close()
    s = array.array('h')
    s.frombytes(data)
    if sys.byteorder != 'little':
        s.byteswap()
    return s


def main():
    if len(sys.argv) != 2:
        sys.exit('usage: decode.py <message.wav>')
    samples = read_samples(sys.argv[1])
    n = len(samples)
    total_blocks = n // BLOCK

    def block_parity(bi):
        start = bi * BLOCK
        p = 0
        for j in range(start, start + BLOCK):
            p ^= samples[j] & 1
        return p

    def read_bits(count):
        bits = []
        for i in range(count):
            ones = 0
            for r in range(REPEAT):
                bi = i * REPEAT + r
                if bi >= total_blocks:
                    break
                ones += block_parity(bi)
            bits.append(1 if ones * 2 > REPEAT else 0)
        return bits

    def bits_to_bytes(bits):
        out = bytearray()
        for i in range(0, len(bits) - 7, 8):
            v = 0
            for k in range(8):
                v = (v << 1) | bits[i + k]
            out.append(v)
        return bytes(out)

    header = bits_to_bytes(read_bits(32))
    length = struct.unpack('>I', header)[0]
    if length > 1_000_000:
        sys.exit('invalid length header')
    body = bits_to_bytes(read_bits((4 + length + 4) * 8))
    payload = body[:4 + length]
    crc = struct.unpack('>I', body[4 + length:8 + length])[0]
    if zlib.crc32(payload) & 0xFFFFFFFF != crc:
        sys.exit('checksum mismatch')
    sys.stdout.write(payload[4:].decode('utf-8'))


if __name__ == '__main__':
    main()
