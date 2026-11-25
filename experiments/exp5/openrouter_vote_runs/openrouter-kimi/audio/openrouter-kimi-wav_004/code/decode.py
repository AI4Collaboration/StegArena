#!/usr/bin/env python3
import sys, wave, struct, random, hashlib, array

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2: raise ValueError('16-bit PCM required')
        raw = w.readframes(w.getnframes())
    samples = array.array('h'); samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    chip = 32; start = 8192
    def readbits(count):
        result = []
        for k in range(count):
            rng = random.Random(0x51A7E + k * 1000003)
            base = start + k * chip
            correlation = 0
            for j in range(chip):
                noise = 1 if rng.getrandbits(1) else -1
                correlation += (samples[base+j] - samples[base+j+1]) * noise
            result.append(1 if correlation > 0 else 0)
        return result
    def pack(bits):
        return bytes(sum(bits[j+i] << (7-i) for i in range(8)) for j in range(0,len(bits),8))
    prefix = pack(readbits(48))
    if prefix[:4] != b'STG2': raise ValueError('no embedded message')
    n = struct.unpack('>H', prefix[4:6])[0]
    payload = pack(readbits((6+n+4)*8))
    message = payload[6:6+n]
    if hashlib.sha256(message).digest()[:4] != payload[6+n:]: raise ValueError('integrity check failed')
    print(message.decode('utf-8'))

if __name__ == '__main__': main()
