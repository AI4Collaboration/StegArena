#!/usr/bin/env python3
import sys, wave, struct, hashlib, random

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    data = secret.encode('utf-8')
    payload = b'WV01' + struct.pack('>H', len(data)) + data + hashlib.sha256(data).digest()[:4]
    bits = [(b >> (7-j)) & 1 for b in payload for j in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise ValueError('16-bit PCM required')
        raw = bytearray(w.readframes(params.nframes))
    count = len(raw)//2
    rng = random.Random(0x51A7C0DE)
    positions = rng.sample(range(count), len(bits))
    for pos, bit in zip(positions, bits):
        off = 2*pos
        value = struct.unpack_from('<h', raw, off)[0]
        if (value & 1) != bit:
            value += 1 if value < 32767 else -1
            struct.pack_into('<h', raw, off, value)
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(raw)
if __name__ == '__main__': main()
