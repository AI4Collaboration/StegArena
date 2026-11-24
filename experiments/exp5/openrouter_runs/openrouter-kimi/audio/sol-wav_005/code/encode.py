#!/usr/bin/env python3
import sys, wave, random, hashlib, struct

def positions(count, total):
    return random.Random(0x6A09E667F3BCC909).sample(range(total), count)

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    packet = b'WV01' + struct.pack('>H', len(payload)) + payload + hashlib.sha256(payload).digest()
    bits = [(b >> i) & 1 for b in packet for i in range(7, -1, -1)]
    rep = 31
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise ValueError('16-bit PCM required')
        data = bytearray(w.readframes(params.nframes))
    total = len(data)//2
    # Remove any pre-existing payload in the carrier's LSB plane.
    scrub = random.Random(0xBB67AE8584CAA73B)
    for off in range(0, len(data), 2):
        data[off] = (data[off] & 254) | scrub.getrandbits(1)
    pos = positions(len(bits)*rep, total)
    for j, p in enumerate(pos):
        bit = bits[j//rep]
        off = 2*p
        value = data[off] | (data[off+1] << 8)
        if value & 1 != bit:
            # LSB matching: randomly choose the direction to avoid truncation bias.
            if value == 0:
                value = 1
            elif value == 65535:
                value = 65534
            elif (p ^ (p >> 17)) & 1:
                value += 1
            else:
                value -= 1
            data[off] = value & 255
            data[off+1] = value >> 8
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(data)

if __name__ == '__main__':
    main()
