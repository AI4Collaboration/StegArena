#!/usr/bin/env python3
import sys, wave, struct, random, zlib

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    data = secret.encode('utf-8')
    payload = b'STGW' + struct.pack('>H', len(data)) + data + struct.pack('>I', zlib.crc32(data))
    bits = [(b >> i) & 1 for b in payload for i in range(7, -1, -1)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())
    if params.sampwidth != 2:
        raise ValueError('16-bit PCM required')
    samples = list(struct.unpack('<%dh' % (len(raw)//2), raw))
    channels = params.nchannels
    usable = len(samples) // channels
    block = 4096
    if usable < len(bits) * block:
        raise ValueError('audio too short')
    block = 4096
    for j, bit in enumerate(bits):
        rng = random.Random(0x51A7E + j * 7919)
        start = j * block * channels
        end = (j+1) * block * channels
        sign = 1 if bit else -1
        for k in range(start, end, channels):
            d = sign * (1 if rng.getrandbits(1) else -1)
            v = samples[k] + d
            samples[k] = 32767 if v > 32767 else (-32768 if v < -32768 else v)
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(struct.pack('<%dh' % len(samples), *samples))

if __name__ == '__main__': main()
