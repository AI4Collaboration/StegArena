#!/usr/bin/env python3
import sys, wave, hashlib, struct, array
from encode import pn_sequence, CHIPS

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM WAV required')
        channels = w.getnchannels()
        data = w.readframes(w.getnframes())
    audio = array.array('h')
    audio.frombytes(data)
    if sys.byteorder != 'little':
        audio.byteswap()
    raw = bytearray()
    current = []
    for i in range(len(audio)//channels//CHIPS):
        seq = pn_sequence(CHIPS, i)
        corr = 0
        for j, chip in enumerate(seq):
            sign = chip
            for c in range(channels):
                corr += audio[(i*CHIPS+j)*channels+c] * sign
        current.append(1 if corr > 0 else 0)
        if len(current) == 8:
            byte = 0
            for bit in current:
                byte = (byte << 1) | bit
            raw.append(byte)
            current = []
            if len(raw) >= 2:
                size = struct.unpack('>H', raw[:2])[0]
                if size > 4096:
                    raise ValueError('watermark not found')
                if len(raw) == 2 + size + 4:
                    payload = bytes(raw[2:2+size])
                    if hashlib.sha256(payload).digest()[:4] != bytes(raw[-4:]):
                        raise ValueError('watermark integrity check failed')
                    sys.stdout.write(payload.decode('utf-8'))
                    return
    raise ValueError('incomplete watermark')

if __name__ == '__main__':
    main()
