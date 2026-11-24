#!/usr/bin/env python3
import sys, wave, struct, hashlib

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input.wav> <secret> <output.wav>')
    src, secret, dst = sys.argv[1:]
    data = secret.encode('utf-8')
    payload = b'WV01' + struct.pack('>H', len(data)) + data + hashlib.sha256(data).digest()[:4]
    bits = [(b >> (7-j)) & 1 for b in payload for j in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2 or params.comptype != 'NONE':
            raise ValueError('16-bit PCM WAV required')
        raw = bytearray(w.readframes(params.nframes))
    count = len(raw)//2
    stride, offset = 12000, 173
    if offset + stride*(len(bits)-1) >= count:
        raise ValueError('audio too short')
    samples = struct.unpack('<%dh' % count, raw)
    changed = 0
    for i, bit in enumerate(bits):
        pos = offset + stride*i
        old = samples[pos]
        new = (old & ~1) | bit
        if new != old:
            struct.pack_into('<h', raw, pos*2, new)
            changed += 1
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(raw)
    print(f'embedded {len(data)} bytes; adjusted {changed} samples', file=sys.stderr)
if __name__ == '__main__': main()
