#!/usr/bin/env python3
import sys, wave, hashlib, struct, array

SEED = b'audio-watermark-v1-7f3a9c'
CHIPS = 7000
AMP = 8

def pn_sequence(n, bit_index):
    out = bytearray()
    counter = 0
    while len(out) < n:
        out.extend(hashlib.sha256(SEED + struct.pack('>II', bit_index, counter)).digest())
        counter += 1
    return [1 if b & 128 else -1 for b in out[:n]]

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    if len(payload) > 65535:
        raise ValueError('secret too long')
    packet = struct.pack('>H', len(payload)) + payload + hashlib.sha256(payload).digest()[:4]
    bits = [(byte >> j) & 1 for byte in packet for j in range(7, -1, -1)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2 or params.comptype != 'NONE':
            raise ValueError('16-bit PCM WAV required')
        frames = w.readframes(params.nframes)
    audio = array.array('h')
    audio.frombytes(frames)
    if sys.byteorder != 'little':
        audio.byteswap()
    channels = params.nchannels
    need = len(bits) * CHIPS
    if need * channels > len(audio):
        raise ValueError('audio too short')
    for i, bit in enumerate(bits):
        seq = pn_sequence(CHIPS, i)
        sign = 1 if bit else -1
        for j, chip in enumerate(seq):
            d = sign * chip * AMP
            for c in range(channels):
                k = (i*CHIPS+j)*channels+c
                x = audio[k]
                if x+d > 32767 or x+d < -32768:
                    d = -d
                audio[k] = x+d
    if sys.byteorder != 'little':
        audio.byteswap()
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(audio.tobytes())

if __name__ == '__main__':
    main()
