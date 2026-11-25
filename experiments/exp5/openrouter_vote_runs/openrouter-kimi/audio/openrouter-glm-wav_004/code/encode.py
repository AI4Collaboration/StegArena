#!/usr/bin/env python3
import sys, wave, array, random, struct, zlib

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    body = b'WV01' + struct.pack('>H', len(payload)) + payload
    body += struct.pack('>I', zlib.crc32(body) & 0xffffffff)
    bits = [(byte >> (7-j)) & 1 for byte in body for j in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise ValueError('16-bit PCM required')
        raw = w.readframes(params.nframes)
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    rng = random.Random(0x51A7C0DE)
    direction = random.Random(0xD1CEC710)
    used = set()
    for bit in bits:
        while True:
            i = rng.randrange(len(samples))
            if i not in used and -32767 < samples[i] < 32767:
                used.add(i); break
        if (samples[i] & 1) != bit:
            samples[i] += 1 if direction.getrandbits(1) else -1
    if sys.byteorder != 'little': samples.byteswap()
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())
if __name__ == '__main__': main()
