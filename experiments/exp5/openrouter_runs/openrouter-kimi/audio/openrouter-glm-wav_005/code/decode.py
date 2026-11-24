#!/usr/bin/env python3
import sys, wave, array, random, struct, zlib

def main():
    if len(sys.argv) != 2: raise SystemExit('usage: decode.py <message.wav>')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2: raise ValueError('16-bit PCM WAV required')
        raw = w.readframes(w.getnframes())
    samples = array.array('h'); samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    rng = random.Random(0x5A17C9E3)
    # The length prefix occupies the first 32 positions.
    pos = rng.sample(range(len(samples)), 32)
    n = int(''.join(str(samples[p] & 1) for p in pos), 2)
    if n > 100000: raise ValueError('invalid payload length')
    count = 32 + 8*n + 32
    positions = rng.sample(range(len(samples)), count)
    data = bytes(sum((samples[positions[8*j+i]] & 1) << (7-i) for i in range(8)) for j in range(n+4))
    payload, check = data[:-4], struct.unpack('>I', data[-4:])[0]
    if zlib.crc32(payload) & 0xffffffff != check: raise ValueError('payload checksum mismatch')
    sys.stdout.write(payload.decode('utf-8'))
if __name__ == '__main__': main()
