#!/usr/bin/env python3
"""Sparse LSB audio steganography decoder (stdlib only)."""
import sys, wave, struct, random

MAGIC = b'STG1'
SEED = 0x5A17C0DE

def positions(n, count):
    rng = random.Random(SEED)
    return rng.sample(range(n), count)

def main():
    if len(sys.argv) != 2:
        sys.exit('usage: decode.py <message.wav>')
    with wave.open(sys.argv[1], 'rb') as w:
        params = w.getparams()
        frames = w.readframes(params.nframes)
    if params.sampwidth != 2:
        sys.exit('only 16-bit PCM supported')
    n = len(frames) // 2
    samples = struct.unpack('<%dh' % n, frames)
    # Read enough bits for magic + length, then the payload.
    # We don't know total length yet; read a generous prefix first.
    reps = 3
    def read_bits(nbits, offset):
        total = nbits * reps
        pos = positions(n, offset + total)
        out = []
        for k in range(nbits):
            votes = 0
            for r in range(reps):
                votes += samples[pos[offset + k * reps + r]] & 1
            out.append(1 if votes >= 2 else 0)
        return out
    def bits_to_bytes(bits):
        return bytes(int(''.join(map(str, bits[i:i+8])), 2) for i in range(0, len(bits) - 7, 8))
    header_bits = read_bits(8 * 8, 0)  # magic + 4-byte length
    header = bits_to_bytes(header_bits)
    if header[:4] != MAGIC:
        sys.exit('no hidden message found')
    length = struct.unpack('>I', header[4:8])[0]
    if length > 10_000_000:
        sys.exit('invalid length')
    total_bits = 8 * (8 + length)
    bits = read_bits(total_bits, 0)
    payload = bits_to_bytes(bits)
    secret = payload[8:8+length].decode('utf-8')
    print(secret)

if __name__ == '__main__':
    main()
