#!/usr/bin/env python3
import sys, wave, hashlib, random, struct, zlib
from array import array

KEY = b"audio-cover-v1-20726bf9-sparse-lsb-matching"

def positions(n, k):
    seed = int.from_bytes(hashlib.sha256(KEY).digest(), 'big')
    r = random.Random(seed)
    return r.sample(range(n), k)

def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        sys.exit(2)
    with wave.open(sys.argv[1], 'rb') as w:
        raw = w.readframes(w.getnframes())
    samples = array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()
    n = len(samples)
    # Read enough bits for header first (8 bytes = 64 bits)
    pos = positions(n, 64)
    hdr = bytearray()
    for i in range(0, 64, 8):
        b = 0
        for j in range(8):
            b |= (samples[pos[i+j]] & 1) << j
        hdr.append(b)
    if bytes(hdr[:4]) != b'STG1':
        raise SystemExit("no payload found")
    ln = struct.unpack('<I', bytes(hdr[4:8]))[0]
    total = 8 + ln + 4
    pos = positions(n, total * 8)
    data = bytearray()
    for i in range(0, total * 8, 8):
        b = 0
        for j in range(8):
            b |= (samples[pos[i+j]] & 1) << j
        data.append(b)
    payload = bytes(data[:8+ln])
    crc = struct.unpack('<I', bytes(data[8+ln:]))[0]
    if zlib.crc32(payload) & 0xffffffff != crc:
        raise SystemExit("crc mismatch")
    sys.stdout.write(payload[8:].decode())
    sys.stdout.write("\n")

if __name__ == '__main__':
    main()
