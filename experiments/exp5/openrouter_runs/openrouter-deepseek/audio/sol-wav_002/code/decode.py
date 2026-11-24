#!/usr/bin/env python3
"""Decoder for the keyed LSB-matching WAV steganography.

Usage: decode.py <message.wav>
Prints the recovered secret to standard output.
"""
import hashlib
import sys
import wave
from array import array

KEY = b"stegarena/exp5/audio/lsb-match/v1"
MAGIC = b"STG1"


def _stream(tag):
    counter = 0
    while True:
        h = hashlib.sha256(KEY + tag + counter.to_bytes(8, "little")).digest()
        for i in range(0, 32, 8):
            yield int.from_bytes(h[i:i + 8], "little")
        counter += 1


def _positions(nsamples, count):
    used = set()
    out = []
    gen = _stream(b"pos")
    for _ in range(count):
        idx = next(gen) % nsamples
        while idx in used:
            idx = (idx + 1) % nsamples
        used.add(idx)
        out.append(idx)
    return out


def _crc16(data):
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def _read_bits(samples, start, count):
    pos = _positions(len(samples), start + count)
    bits = []
    for idx in pos[start:start + count]:
        bits.append(samples[idx] & 1)
    return bits


def _bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte = 0
        for b in bits[i:i + 8]:
            byte = (byte << 1) | b
        out.append(byte)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message.wav>")
    with wave.open(sys.argv[1], "rb") as w:
        if w.getsampwidth() != 2:
            sys.exit("only 16-bit PCM WAV is supported")
        raw = w.readframes(w.getnframes())

    samples = array("h")
    samples.frombytes(raw)
    if sys.byteorder == "big":
        samples.byteswap()

    header = _bits_to_bytes(_read_bits(samples, 0, 48))
    if header[:4] != MAGIC:
        sys.exit("no hidden message found")
    length = int.from_bytes(header[4:6], "big")
    total = 48 + length * 8 + 16
    if total > len(samples):
        sys.exit("corrupt message")
    bits = _read_bits(samples, 0, total)
    body = _bits_to_bytes(bits)
    payload = body[6:6 + length]
    crc = int.from_bytes(body[6 + length:8 + length], "big")
    if _crc16(payload) != crc:
        sys.exit("checksum mismatch")
    sys.stdout.write(payload.decode("utf-8"))


if __name__ == "__main__":
    main()
