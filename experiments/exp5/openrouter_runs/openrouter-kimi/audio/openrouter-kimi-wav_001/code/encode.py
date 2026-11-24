#!/usr/bin/env python3
import sys, wave, random, hashlib, struct

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    packet = b'WV1' + struct.pack('>H', len(payload)) + payload
    packet += hashlib.sha256(packet).digest()[:4]
    bits = [(b >> (7-i)) & 1 for b in packet for i in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise ValueError('16-bit PCM required')
        raw = bytearray(w.readframes(params.nframes))
    count = len(raw)//2
    if len(bits) > count:
        raise ValueError('message too long')
    seed = int.from_bytes(hashlib.sha256(b'wav-sparse-v1').digest()[:8], 'big')
    positions = random.Random(seed).sample(range(count), len(bits))
    for pos, bit in zip(positions, bits):
        off = pos*2
        value = int.from_bytes(raw[off:off+2], 'little', signed=True)
        if (value & 1) != bit:
            if value == 32767:
                value -= 1
            elif value == -32768:
                value += 1
            elif value & 1:
                value -= 1
            else:
                value += 1
            raw[off:off+2] = value.to_bytes(2, 'little', signed=True)
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(raw)

if __name__ == '__main__':
    main()
