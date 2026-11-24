#!/usr/bin/env python3
"""Decoder for the spread-spectrum audio steganography encoder.

Usage: decode.py <message.wav>
Prints the recovered secret to stdout.
"""
import sys, wave, array, zlib, struct

SEED = 0x9E3779B97F4A7C15
AMP = 1500
BLOCK = 300
REPS = 3
MASK = (1 << 64) - 1


def pn_stream(seed, count):
    s = seed & MASK
    for _ in range(count):
        s ^= (s << 13) & MASK
        s ^= (s >> 7)
        s ^= (s << 17) & MASK
        yield 1 if (s & 1) else -1


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        return 2
    with wave.open(sys.argv[1], 'rb') as w:
        params = w.getparams()
        if params.nchannels != 2 or params.sampwidth != 2:
            raise ValueError("expected 16-bit stereo WAV")
        raw = w.readframes(params.nframes)
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()

    def read_bits(nbits):
        out = []
        signs = pn_stream(SEED, nbits * REPS * BLOCK)
        idx = 0
        for _ in range(nbits):
            votes = 0
            for _ in range(REPS):
                corr = 0
                for _ in range(BLOCK):
                    corr += (samples[2 * idx] + samples[2 * idx + 1]) * next(signs)
                    idx += 1
                votes += 1 if corr > 0 else 0
            out.append(1 if votes * 2 > REPS else 0)
        return out

    def bits_to_bytes(bits):
        out = bytearray()
        for i in range(0, len(bits), 8):
            v = 0
            for b in bits[i:i + 8]:
                v = (v << 1) | b
            out.append(v)
        return bytes(out)

    len_bits = read_bits(16)
    length = int.from_bytes(bits_to_bytes(len_bits), 'big')
    if length > 65535:
        raise ValueError("invalid length")
    total_bits = (2 + length + 4) * 8
    all_bits = read_bits(total_bits)
    packet = bits_to_bytes(all_bits)
    payload = packet[2:2 + length]
    crc = struct.unpack('>I', packet[2 + length:2 + length + 4])[0]
    if (zlib.crc32(payload) & 0xffffffff) != crc:
        raise ValueError("CRC check failed")
    sys.stdout.write(payload.decode('utf-8'))
    sys.stdout.write('\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
