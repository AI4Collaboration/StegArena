#!/usr/bin/env python3
import sys, wave, array, random, hashlib

MAGIC = b'AUDSTG1\0'
CAPACITY = 4096
SEED = 0x51A7C3

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message.wav>')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM WAV required')
        raw = w.readframes(w.getnframes())
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()
    positions = random.Random(SEED).sample(range(len(samples)), CAPACITY)
    def read_bytes(start, count):
        out = bytearray()
        for i in range(start, start + count * 8, 8):
            value = 0
            for pos in positions[i:i+8]:
                value = (value << 1) | (samples[pos] & 1)
            out.append(value)
        return bytes(out)
    header = read_bytes(0, len(MAGIC) + 1)
    if header[:-1] != MAGIC:
        raise ValueError('no embedded message')
    size = header[-1]
    body = read_bytes((len(MAGIC) + 1) * 8, size + 32)
    payload, digest = body[:size], body[size:]
    if hashlib.sha256(payload).digest() != digest:
        raise ValueError('embedded message failed integrity check')
    sys.stdout.write(payload.decode('utf-8'))

if __name__ == '__main__':
    main()
