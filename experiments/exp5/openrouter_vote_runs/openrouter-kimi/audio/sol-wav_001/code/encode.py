#!/usr/bin/env python3
import sys, wave, array, math, cmath, hashlib, random
SEED = 0x6A09E667F3BCC909
BASE = 18000
SPACING = 100
AMPLITUDE = 3000.0

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input.wav> <secret> <output.wav>')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    packet = len(payload).to_bytes(2, 'big') + hashlib.sha256(payload).digest() + payload
    bits = [(byte >> (7-i)) & 1 for byte in packet for i in range(8)]
    with wave.open(src, 'rb') as w:
        p = w.getparams()
        if p.sampwidth != 2 or p.nchannels != 2 or p.framerate != 44100:
            raise ValueError('44.1 kHz stereo 16-bit PCM WAV required')
        samples = array.array('h'); samples.frombytes(w.readframes(p.nframes))
    n = p.nframes
    block = 4096
    rng = random.Random(SEED)
    phases = [rng.random() * 2 * math.pi for _ in bits]
    # Independent ultrasonic BPSK tones; each bit occupies one full block.
    for b, bit in enumerate(bits):
        start = b * block
        if start + block > n: raise ValueError('message too long')
        freq = BASE + (b % 32) * SPACING
        sign = 1 if bit else -1
        phase = phases[b]
        for t in range(block):
            v = int(round(sign * AMPLITUDE * math.sin(2*math.pi*freq*t/block + phase)))
            j = 2*(start+t)
            samples[j] = max(-32768,min(32767,samples[j]+v))
            samples[j+1] = max(-32768,min(32767,samples[j+1]+v))
    with wave.open(dst,'wb') as w:
        w.setparams(p); w.writeframes(samples.tobytes())
if __name__ == '__main__': main()
