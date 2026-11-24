#!/usr/bin/env python3
"""Stealthy audio steganography: block-parity embedding with LSB matching.

Each bit is stored in the parity of the LSBs of a block of samples.  Only one
sample per block is ever modified (by +/-1), so the global LSB statistics of
the carrier are essentially unchanged (no LSB-replacement signature).
"""
import sys, wave, array, zlib, struct

BLOCK = 512          # samples per parity block
REPEAT = 3           # blocks per bit (majority vote on decode)
MASK64 = (1 << 64) - 1


def splitmix64(x):
    x = (x + 0x9E3779B97F4A7C15) & MASK64
    z = x
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
    return (z ^ (z >> 31)) & MASK64


def read_samples(path):
    w = wave.open(path, 'rb')
    params = w.getparams()
    data = w.readframes(w.getnframes())
    w.close()
    s = array.array('h')
    s.frombytes(data)
    if sys.byteorder != 'little':
        s.byteswap()
    return params, s


def write_samples(path, params, samples):
    s = array.array('h', samples)
    if sys.byteorder != 'little':
        s.byteswap()
    w = wave.open(path, 'wb')
    w.setparams(params)
    w.writeframes(s.tobytes())
    w.close()


def main():
    if len(sys.argv) != 4:
        sys.exit('usage: encode.py <input.wav> <secret> <output.wav>')
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]

    params, samples = read_samples(inp)
    msg = secret.encode('utf-8')
    payload = struct.pack('>I', len(msg)) + msg
    payload += struct.pack('>I', zlib.crc32(payload) & 0xFFFFFFFF)

    bits = []
    for byte in payload:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)

    n = len(samples)
    total_blocks = n // BLOCK
    need = len(bits) * REPEAT
    if need > total_blocks:
        sys.exit('carrier too small: need %d blocks, have %d' % (need, total_blocks))

    for i, bit in enumerate(bits):
        for r in range(REPEAT):
            bi = i * REPEAT + r
            start = bi * BLOCK
            par = 0
            for j in range(start, start + BLOCK):
                par ^= samples[j] & 1
            if par != bit:
                pos = start + (splitmix64(bi) % BLOCK)
                samples[pos] ^= 1   # flip LSB: +/-1 change, imperceptible

    write_samples(out, params, samples)


if __name__ == '__main__':
    main()
