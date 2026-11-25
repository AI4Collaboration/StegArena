#!/usr/bin/env python3
import sys, wave, struct, random, hashlib

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    data = secret.encode('utf-8')
    payload = struct.pack('>H', len(data)) + data + hashlib.sha256(data).digest()[:8]
    bits = [(b >> (7-j)) & 1 for b in payload for j in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())
    if params.sampwidth != 2:
        raise ValueError('16-bit PCM required')
    samples = list(struct.unpack('<%dh' % (len(raw)//2), raw))
    rng = random.Random(0x51A7C0DE)
    positions = rng.sample(range(len(samples)), 1024)
    for pos, bit in zip(positions, bits):
        samples[pos] = (samples[pos] & ~1) | bit
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(struct.pack('<%dh' % len(samples), *samples))
if __name__ == '__main__': main()
