#!/usr/bin/env python3
import sys, wave, array, struct, random
SEED = 0x51A7C3

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input.wav> <secret> <output.wav>')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    packet = b'WAV2' + struct.pack('>I', len(payload)) + payload
    bits = [(b >> j) & 1 for b in packet for j in range(7, -1, -1)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise ValueError('16-bit PCM required')
        samples = array.array('h', w.readframes(params.nframes))
    n = len(samples)
    block = n // len(bits)
    if block < 100:
        raise ValueError('message too long')
    # Re-read to avoid retaining a sliced copy during output.
    with wave.open(src, 'rb') as w:
        original = array.array('h', w.readframes(params.nframes))
    rng = random.Random(SEED)
    for k, bit in enumerate(bits):
        sign = 1 if bit else -1
        start = k * block
        for i in range(start, start + block):
            chip = 1 if rng.getrandbits(1) else -1
            original[i] = max(-32768, min(32767, original[i] + sign * chip))
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(original.tobytes())

if __name__ == '__main__':
    main()
