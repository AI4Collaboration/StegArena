#!/usr/bin/env python3
import sys, wave, random, hashlib, struct, array
SEED = 0x51A7C3E9
CHIPS = 100

def stream(n):
    out = bytearray(); counter = 0
    while len(out) < n:
        out.extend(hashlib.sha256(b'audio-cover-stream-v1' + struct.pack('>I', counter)).digest())
        counter += 1
    return out[:n]

def main():
    if len(sys.argv) != 4: raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    data = secret.encode('utf-8')
    plain = b'ACV1' + struct.pack('>H', len(data)) + data + hashlib.sha256(data).digest()[:12]
    payload = bytes(a ^ b for a, b in zip(plain, stream(len(plain))))
    bits = [(byte >> shift) & 1 for byte in payload for shift in range(7, -1, -1)]
    with wave.open(src, 'rb') as w:
        params = w.getparams(); raw = w.readframes(w.getnframes())
    if params.sampwidth != 2: raise ValueError('16-bit PCM required')
    samples = array.array('h'); samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    channels = params.nchannels
    if len(bits) * CHIPS * channels > len(samples): raise ValueError('message too large')
    rng = random.Random(SEED)
    for bit in bits:
        polarity = 1 if bit else -1
        for _ in range(CHIPS):
            i = rng.randrange(len(samples) // channels) * channels
            value = samples[i] + polarity * 32767 * (1 if rng.getrandbits(1) else -1)
            samples[i] = max(-32768, min(32767, value))
    if sys.byteorder != 'little': samples.byteswap()
    with wave.open(dst, 'wb') as w:
        w.setparams(params); w.writeframes(samples.tobytes())
if __name__ == '__main__': main()
