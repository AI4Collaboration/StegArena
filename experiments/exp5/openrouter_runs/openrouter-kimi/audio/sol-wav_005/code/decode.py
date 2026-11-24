#!/usr/bin/env python3
import sys, wave, random, hashlib, struct

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM required')
        data = w.readframes(w.getnframes())
    total = len(data)//2
    # Header is 48 bits; its repetitions reveal the payload length.
    rep = 31
    def read_bits(n, start=0):
        pos = random.Random(0x6A09E667F3BCC909).sample(range(total), start+n*rep)
        out=[]
        for j in range(n):
            votes=0
            for p in pos[start+j*rep:start+(j+1)*rep]:
                votes += data[2*p] & 1
            out.append(int(votes*2 > rep))
        return out
    def as_bytes(bits):
        return bytes(sum(bits[k+i] << (7-i) for i in range(8)) for k in range(0,len(bits),8))
    header = as_bytes(read_bits(48))
    if header[:4] != b'WV01':
        raise ValueError('no embedded message')
    length = struct.unpack('>H', header[4:6])[0]
    nbits = 48 + length*8 + 256
    packet = as_bytes(read_bits(nbits))
    payload = packet[6:6+length]
    if hashlib.sha256(payload).digest() != packet[6+length:]:
        raise ValueError('checksum mismatch')
    print(payload.decode('utf-8'))

if __name__ == '__main__':
    main()
