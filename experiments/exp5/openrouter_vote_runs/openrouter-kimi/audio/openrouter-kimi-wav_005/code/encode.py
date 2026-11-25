#!/usr/bin/env python3
import sys, wave, struct, random, hashlib, array

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    data = secret.encode('utf-8')
    payload = b'WV1' + bytes([len(data)]) + data + hashlib.sha256(data).digest()[:4]
    bits = [(b >> i) & 1 for b in payload for i in range(7, -1, -1)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise ValueError('16-bit PCM required')
        raw = bytearray(w.readframes(params.nframes))
    count = len(raw)//2
    out = array.array('h'); out.frombytes(raw)
    reps = 31
    rng = random.Random(0x51A7C0DE)
    positions = rng.sample(range(1024, count), len(bits)*reps)
    for j, pos in enumerate(positions):
        bit = bits[j//reps]
        out[pos] = (out[pos] & ~1) | bit
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(out.tobytes())

if __name__ == '__main__': main()
