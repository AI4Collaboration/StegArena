#!/usr/bin/env python3
"""Hide a secret inside a WAV file using sparse LSB matching.

Usage: encode.py <input.wav> <secret> <output.wav>
"""
import sys, wave, random, struct, zlib

KEY = 0x5EEDC0DE
MAGIC = b"STG1"
MAX_POS = 8 * (8 + 4 + 65536)


def bits_from_bytes(data: bytes):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = secret.encode("utf-8")
    packet = MAGIC + struct.pack(">I", len(payload)) + payload
    packet += struct.pack(">I", zlib.crc32(packet) & 0xFFFFFFFF)
    bits = list(bits_from_bytes(packet))

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        raw = bytearray(w.readframes(w.getnframes()))

    nch = params.nchannels
    sw = params.sampwidth
    if sw != 2:
        raise SystemExit("only 16-bit PCM supported")
    nsamples = len(raw) // 2
    if len(bits) > min(nsamples, MAX_POS):
        raise SystemExit("audio too short")

    rng = random.Random(KEY)
    # Sparse, pseudo-random positions spread over the whole file.
    positions = rng.sample(range(nsamples), min(nsamples, MAX_POS))

    for pos, bit in zip(positions, bits):
        off = pos * 2
        val = struct.unpack_from("<h", raw, off)[0]
        if (val & 1) != bit:
            # LSB matching: randomly move +1 or -1 so the histogram is preserved.
            if val >= 32767:
                val -= 1
            elif val <= -32768:
                val += 1
            else:
                val += 1 if rng.getrandbits(1) else -1
            struct.pack_into("<h", raw, off, val)

    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(bytes(raw))


if __name__ == "__main__":
    main()
