#!/usr/bin/env python3
import sys, wave, array, random, hashlib, struct

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    data = secret.encode('utf-8')
    payload = b'WV01' + struct.pack('>H', len(data)) + data + hashlib.sha256(data).digest()[:8]
    bits = [(b >> (7-i)) & 1 for b in payload for i in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2 or params.comptype != 'NONE':
            raise ValueError('16-bit uncompressed PCM required')
        raw = w.readframes(params.nframes)
    samples = array.array('h'); samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    rng = random.Random(0x51A7C3)
    positions = rng.sample(range(len(samples)), len(bits))
    for pos, bit in zip(positions, bits):
        v = samples[pos]
        # Preserve the negative-zero convention while changing only the LSB.
        samples[pos] = (v & ~1) | bit
    if sys.byteorder != 'little': samples.byteswap()
    with wave.open(dst, 'wb') as w:
        w.setparams(params); w.writeframes(samples.tobytes())

if __name__ == '__main__': main()
