#!/usr/bin/env python3
import sys, wave, array, random, struct, zlib

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input.wav> <secret> <output.wav>')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    packet = struct.pack('>I', len(payload)) + payload + struct.pack('>I', zlib.crc32(payload) & 0xffffffff)
    bits = [(b >> (7-i)) & 1 for b in packet for i in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2 or params.comptype != 'NONE':
            raise ValueError('16-bit PCM WAV required')
        raw = w.readframes(params.nframes)
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    if len(samples) < len(bits): raise ValueError('audio too short')
    rng = random.Random(0x5A17C9E3)
    positions = rng.sample(range(len(samples)), len(bits))
    for pos, bit in zip(positions, bits):
        samples[pos] = (samples[pos] & ~1) | bit
    if sys.byteorder != 'little': samples.byteswap()
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())
if __name__ == '__main__': main()
