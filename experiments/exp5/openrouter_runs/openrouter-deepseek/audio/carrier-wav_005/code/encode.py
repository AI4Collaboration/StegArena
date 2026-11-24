#!/usr/bin/env python3
"""Low-rate LSB-matching audio steganography encoder.

Usage: encode.py <input.wav> <secret> <output.wav>
"""
import sys, wave, struct

MAGIC = b"STG1"
SEED = 0x9E3779B97F4A7C15

class SplitMix64:
    def __init__(self, seed):
        self.state = seed & 0xFFFFFFFFFFFFFFFF
    def next(self):
        self.state = (self.state + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        return z ^ (z >> 31)

def positions(total, count, seed):
    rng = SplitMix64(seed)
    seen = set()
    out = []
    while len(out) < count:
        p = rng.next() % total
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out

def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = MAGIC + struct.pack(">I", len(secret.encode("utf-8"))) + secret.encode("utf-8")
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        frames = bytearray(w.readframes(w.getnframes()))
    if params.sampwidth != 2:
        raise SystemExit("only 16-bit PCM supported")
    nch = params.nchannels
    total = len(frames) // 2
    if len(bits) > total:
        raise SystemExit("audio too short")
    pos = positions(total, len(bits), SEED)
    rng = SplitMix64(SEED ^ 0xD1B54A32D192ED03)
    for bit, p in zip(bits, pos):
        off = p * 2
        val = struct.unpack_from("<h", frames, off)[0]
        if (val & 1) != bit:
            # LSB matching: choose +1 or -1 pseudo-randomly, stay in range
            if val == 32767:
                delta = -1
            elif val == -32768:
                delta = 1
            else:
                delta = 1 if (rng.next() & 1) else -1
            val += delta
            struct.pack_into("<h", frames, off, val)
    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(bytes(frames))

if __name__ == "__main__":
    main()
