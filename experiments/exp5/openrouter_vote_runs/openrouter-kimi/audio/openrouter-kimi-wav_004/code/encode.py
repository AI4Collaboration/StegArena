#!/usr/bin/env python3
import sys, wave, struct, random, hashlib, array, math

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    data = secret.encode('utf-8')
    payload = b'STG2' + struct.pack('>H', len(data)) + data + hashlib.sha256(data).digest()[:4]
    bits = [(b >> i) & 1 for b in payload for i in range(7, -1, -1)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())
    if params.sampwidth != 2:
        raise ValueError('16-bit PCM required')
    samples = array.array('h'); samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    n = len(samples)
    # Each bit is spread over a long, independent pseudorandom carrier.
    # The tiny per-sample changes are masked by the original recording.
    chip = 32
    start = 8192
    for k, bit in enumerate(bits):
        rng = random.Random(0x51A7E + k * 1000003)
        base = start + k * chip
        sign = 1 if bit else -1
        for j in range(chip):
            p = base + j
            noise = 1 if rng.getrandbits(1) else -1
            samples[p] = max(-32768, min(32767, samples[p] + 512 * sign * noise))
            samples[p+1] = max(-32768, min(32767, samples[p+1] - 512 * sign * noise))
    out = samples.tobytes()
    if sys.byteorder != 'little':
        a = array.array('h'); a.frombytes(out); a.byteswap(); out = a.tobytes()
    with wave.open(dst, 'wb') as w:
        w.setparams(params); w.writeframes(out)

if __name__ == '__main__': main()
