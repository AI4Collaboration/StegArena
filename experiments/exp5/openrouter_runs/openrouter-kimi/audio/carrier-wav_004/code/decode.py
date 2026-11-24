#!/usr/bin/env python3
import sys, wave, array, random, hashlib, struct

def main():
    if len(sys.argv) != 2: raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2: raise ValueError('16-bit PCM required')
        raw = w.readframes(w.getnframes())
    samples = array.array('h'); samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    # The length is in the header, so try the valid payload lengths and verify
    # the cryptographic checksum. This also rejects unmarked audio cleanly.
    for n in range(1, 4097):
        total = 14 + n
        rng = random.Random(0x51A7C3)
        positions = rng.sample(range(len(samples)), total*8)
        out = bytes(sum((samples[p] & 1) << (7-i) for i,p in enumerate(positions[j:j+8])) for j in range(0,total*8,8))
        if out[:4] == b'WV01' and struct.unpack('>H',out[4:6])[0] == n:
            msg = out[6:6+n]
            if out[6+n:] == hashlib.sha256(msg).digest()[:8]:
                print(msg.decode('utf-8')); return
    raise ValueError('no valid embedded message')

if __name__ == '__main__': main()
