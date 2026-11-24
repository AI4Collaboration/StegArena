#!/usr/bin/env python3
import sys, wave, struct, hashlib, random, math

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    data = secret.encode('utf-8')
    if len(data) > 255: raise ValueError('secret too long')
    payload = bytes([len(data)]) + data
    bits = [(b >> i) & 1 for b in payload for i in range(8)]
    with wave.open(src, 'rb') as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 2 or w.getframerate() != 44100:
            raise ValueError('expected stereo 16-bit 44.1 kHz WAV')
        params = w.getparams(); raw = w.readframes(w.getnframes())
    n = len(raw)//2
    samples = list(struct.unpack('<%dh' % n, raw))
    # A long, deterministic, low-level spread-spectrum watermark.  The
    # repetition and soft correlation make decoding insensitive to rounding.
    chip = 256
    need = len(bits)*chip*2*31
    if need > n: raise ValueError('audio too short')
    seed = int.from_bytes(hashlib.sha256(b'audio-watermark-v1').digest()[:8], 'little')
    rng = random.Random(seed)
    pn = [1 if rng.getrandbits(1) else -1 for _ in range(chip)]
    rounding = random.Random(seed ^ 0x9e3779b97f4a7c15)
    amp = 384.0
    for k, bit in enumerate(bits):
      for rep in range(15):
        sign = 1.0 if bit else -1.0
        base = (k*15+rep)*chip*2
        for j, p in enumerate(pn):
            d = amp*sign*p
            for c in (0,1):
                q = base+2*j+c
                v = samples[q] + d
                # stochastic rounding avoids a systematic quantization signature
                lo = math.floor(v); frac = v-lo
                v = lo + (1 if rounding.random() < frac else 0)
                samples[q] = -32768 if v < -32768 else 32767 if v > 32767 else v
    with wave.open(dst, 'wb') as w:
        w.setparams(params); w.writeframes(struct.pack('<%dh' % n, *samples))

if __name__ == '__main__': main()
