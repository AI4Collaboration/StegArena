#!/usr/bin/env python3
"""Spread-spectrum audio steganography encoder.

Usage: encode.py <input.wav> <secret> <output.wav>

The secret is encoded as a length-prefixed, CRC-protected byte string.  Each
bit is spread over a block of stereo frames using a deterministic +/-1 PN
sequence.  The same tiny noise-like signal is added to both channels, so the
stereo image is preserved and the modification stays far below the programme
material's noise floor.  Only as many frames as needed are kept.
"""
import sys, wave, array, zlib, struct

SEED = 0x9E3779B97F4A7C15
AMP = 1500         # amplitude of the spread-spectrum signal (16-bit units)
BLOCK = 300        # frames per repetition of one bit
REPS = 3           # majority-vote repetitions
MASK = (1 << 64) - 1


def pn_stream(seed, count):
    s = seed & MASK
    for _ in range(count):
        s ^= (s << 13) & MASK
        s ^= (s >> 7)
        s ^= (s << 17) & MASK
        yield 1 if (s & 1) else -1


def bits_from_bytes(data):
    for byte in data:
        for shift in range(7, -1, -1):
            yield (byte >> shift) & 1


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = secret.encode('utf-8')
    if len(payload) > 65535:
        raise ValueError("secret too long")
    packet = struct.pack('>H', len(payload)) + payload + struct.pack('>I', zlib.crc32(payload) & 0xffffffff)
    bits = list(bits_from_bytes(packet))
    needed = len(bits) * REPS * BLOCK

    with wave.open(inp, 'rb') as w:
        params = w.getparams()
        if params.nchannels != 2 or params.sampwidth != 2:
            raise ValueError("expected 16-bit stereo WAV")
        if needed > params.nframes:
            raise ValueError(f"input too short: need {needed} frames, have {params.nframes}")
        raw = w.readframes(needed)

    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()

    signs = pn_stream(SEED, needed)
    idx = 0
    for bit in bits:
        for _ in range(REPS):
            delta = AMP if bit else -AMP
            for _ in range(BLOCK):
                d = delta * next(signs)
                samples[2 * idx] = max(-32768, min(32767, samples[2 * idx] + d))
                samples[2 * idx + 1] = max(-32768, min(32767, samples[2 * idx + 1] + d))
                idx += 1

    if sys.byteorder != 'little':
        samples.byteswap()
    with wave.open(outp, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())
    return 0


if __name__ == '__main__':
    sys.exit(main())
