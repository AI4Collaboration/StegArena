#!/usr/bin/env python3
import sys, wave, array, random, hashlib, zlib

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    packet = b'WV01' + len(payload).to_bytes(2, 'big') + payload + zlib.crc32(payload).to_bytes(4, 'big')
    bits = [(byte >> (7-j)) & 1 for byte in packet for j in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise ValueError('16-bit PCM required')
        samples = array.array('h', w.readframes(params.nframes))
    if sys.byteorder != 'little':
        samples.byteswap()
    if len(samples) < len(bits) * 100:
        raise ValueError('audio too short')
    rng = random.Random(int.from_bytes(hashlib.sha256(b'wav-message-v1').digest(), 'big'))
    positions = rng.sample(range(len(samples)), 8192)[:len(bits)]
    for pos, bit in zip(positions, bits):
        samples[pos] = (samples[pos] & ~1) | bit
    if sys.byteorder != 'little':
        samples.byteswap()
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())

if __name__ == '__main__':
    main()
