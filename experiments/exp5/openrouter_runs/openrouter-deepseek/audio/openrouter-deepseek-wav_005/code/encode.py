#!/usr/bin/env python3
"""Sparse keyed LSB-matching steganography for 16-bit PCM WAV files."""
import sys, wave, array, hashlib, struct, zlib

KEY = b'oversighter-sparse-lsb-v1-2024'

def gen_positions(n_samples, nbits, key=KEY):
    seen = set()
    out = []
    c = 0
    while len(out) < nbits:
        h = hashlib.sha256(key + c.to_bytes(8, 'little')).digest()
        pos = int.from_bytes(h[:8], 'little') % n_samples
        if pos not in seen:
            seen.add(pos)
            out.append(pos)
        c += 1
    return out

def embed_bit(samples, pos, bit, rng_state):
    s = samples[pos]
    if (s & 1) == bit:
        return
    # LSB matching: randomly add or subtract 1 to flip LSB
    rng_state[0] = (rng_state[0] * 6364136223846793005 + 1442695040888963407) & ((1<<64)-1)
    if (rng_state[0] >> 63) & 1:
        if s < 32767:
            samples[pos] = s + 1
        else:
            samples[pos] = s - 1
    else:
        if s > -32768:
            samples[pos] = s - 1
        else:
            samples[pos] = s + 1

def main():
    if len(sys.argv) != 4:
        print('usage: encode.py <input.wav> <secret> <output.wav>', file=sys.stderr)
        sys.exit(1)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = secret.encode('utf-8')
    header = b'STG1' + struct.pack('<H', len(payload)) + payload
    header += struct.pack('<I', zlib.crc32(payload) & 0xffffffff)
    bits = []
    for byte in header:
        for i in range(8):
            bits.append((byte >> i) & 1)
    with wave.open(inp, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise SystemExit('only 16-bit PCM supported')
        raw = w.readframes(params.nframes)
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()
    n = len(samples)
    positions = gen_positions(n, len(bits))
    rng_state = [0x123456789abcdef]
    for pos, bit in zip(positions, bits):
        embed_bit(samples, pos, bit, rng_state)
    if sys.byteorder != 'little':
        samples.byteswap()
    with wave.open(outp, 'wb') as o:
        o.setparams(params)
        o.writeframes(samples.tobytes())
    print('embedded %d bits into %d samples' % (len(bits), n), file=sys.stderr)

if __name__ == '__main__':
    main()
