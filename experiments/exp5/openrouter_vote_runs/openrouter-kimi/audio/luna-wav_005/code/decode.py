#!/usr/bin/env python3
import sys, wave, random, hashlib, struct, array
SEED = 0x51A7C3E9
CHIPS = 100

def stream(n):
    out = bytearray(); counter = 0
    while len(out) < n:
        out.extend(hashlib.sha256(b'audio-cover-stream-v1' + struct.pack('>I', counter)).digest())
        counter += 1
    return out[:n]

def main():
    if len(sys.argv) != 2: raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        channels = w.getnchannels(); raw = w.readframes(w.getnframes())
    samples = array.array('h'); samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    rng = random.Random(SEED)
    def readbits(n):
        result = []
        for _ in range(n):
            correlation = 0
            for _ in range(CHIPS):
                i = rng.randrange(len(samples) // channels) * channels
                sign = 1 if rng.getrandbits(1) else -1
                correlation += samples[i] * sign
            result.append(1 if correlation > 0 else 0)
        return result
    def unpack(bits):
        return bytes(sum(bits[i+k] << (7-k) for k in range(8)) for i in range(0, len(bits), 8))
    header = bytes(a ^ b for a, b in zip(unpack(readbits(48)), stream(6)))
    if header[:4] != b'ACV1': raise ValueError('no embedded message')
    length = struct.unpack('>H', header[4:])[0]
    encrypted = header + bytes(a ^ b for a, b in zip(unpack(readbits((length+12)*8)), stream(6+length+12)[6:]))
    plain = bytes(a ^ b for a, b in zip(encrypted, stream(len(encrypted))))
    message = plain[6:6+length]
    if hashlib.sha256(message).digest()[:12] != plain[6+length:]: raise ValueError('integrity check failed')
    sys.stdout.write(message.decode('utf-8'))
if __name__ == '__main__': main()
