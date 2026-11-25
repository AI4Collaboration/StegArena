#!/usr/bin/env python3
import sys, wave, array, random, math
SEED = 0x51ED270B

def payload_bits(secret):
    raw = secret.encode('utf-8')
    data = b'SS2' + len(raw).to_bytes(2, 'big') + raw
    return [(b >> (7-i)) & 1 for b in data for i in range(8)]

def main():
    if len(sys.argv) != 4: raise SystemExit('usage: encode.py input.wav secret output.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        params = w.getparams(); raw = w.readframes(w.getnframes())
    a = array.array('h'); a.frombytes(raw)
    if sys.byteorder != 'little': a.byteswap()
    bits = payload_bits(sys.argv[2]); n = len(bits)
    block = 16384
    if n * block > len(a): raise ValueError('audio too short')
    # A different, long pseudo-random carrier for every symbol makes the
    # embedding spectrally white and avoids sample-parity artifacts.
    rng = random.Random(SEED)
    start = 0
    for bit in bits:
        end = start + block
        energy = 0
        for i in range(start, end): energy += a[i]*a[i]
        rms = math.sqrt(energy/(end-start))
        amp = max(1.0, min(400.0, rms*0.027))
        for i in range(start, end):
            carrier = 1 if rng.getrandbits(1) else -1
            v = a[i] + (carrier if bit else -carrier)*amp
            a[i] = max(-32768, min(32767, round(v)))
        start = end
    if sys.byteorder != 'little': a.byteswap()
    with wave.open(sys.argv[3], 'wb') as w:
        w.setparams(params); w.writeframes(a.tobytes())
if __name__ == '__main__': main()
