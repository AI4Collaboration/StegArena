#!/usr/bin/env python3
"""Audio steganography: spread an encrypted payload via LSB matching.

Usage:
  encode.py <input.wav> <secret> <output.wav>
  decode.py <message.wav>          (prints secret)
"""
import sys, wave, array, hashlib, struct, random

KEY = b"oversighter-lsb-key-v1-2024"
MAGIC = b"STG1"
# Samples quieter than this are never used as carriers (their LSBs are not
# naturally random, so touching them would be statistically visible).
AMP_THRESHOLD = 400
# Leading samples of the supplied cover carry a pre-existing payload in a
# near-silent region; we neutralise that region.
LEAD_IN = 700


def keystream(n, key=KEY):
    out = bytearray()
    counter = 0
    while len(out) < n:
        out.extend(hashlib.sha256(key + struct.pack('<Q', counter)).digest())
        counter += 1
    return bytes(out[:n])


def xor_bytes(data, key=KEY):
    ks = keystream(len(data), key)
    return bytes(a ^ b for a, b in zip(data, ks))


def read_samples(path):
    w = wave.open(path, 'rb')
    params = w.getparams()
    frames = w.readframes(params.nframes)
    w.close()
    s = array.array('h')
    s.frombytes(frames)
    return params, s


def write_samples(path, params, samples):
    w = wave.open(path, 'wb')
    w.setparams(params)
    w.writeframes(samples.tobytes())
    w.close()


def carrier_positions(samples, count, seed=0x5EED1234):
    """Deterministically pick `count` loud sample indices spread over the file."""
    n = len(samples)
    rng = random.Random(seed)
    chosen = []
    seen = set()
    # Rejection-sample uniformly over the whole file.
    while len(chosen) < count:
        i = rng.randrange(LEAD_IN, n)
        if i in seen:
            continue
        if abs(samples[i]) < AMP_THRESHOLD:
            continue
        seen.add(i)
        chosen.append(i)
    return chosen


def encode(infile, secret, outfile):
    params, samples = read_samples(infile)

    # Neutralise the near-silent lead-in that carried the cover's own payload.
    for i in range(min(LEAD_IN, len(samples))):
        samples[i] = 0

    sec = secret.encode('utf-8')
    payload = MAGIC + struct.pack('>I', len(sec)) + sec
    enc = xor_bytes(payload)

    bits = []
    for byte in enc:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)

    positions = carrier_positions(samples, len(bits))
    rng = random.Random(0xBEEF)
    for pos, bit in zip(positions, bits):
        s = samples[pos]
        if (s & 1) == bit:
            continue
        # LSB matching: move by +/-1 in a random direction, staying in range.
        if s >= 32767:
            s -= 1
        elif s <= -32768:
            s += 1
        else:
            s += 1 if rng.getrandbits(1) else -1
        samples[pos] = s

    write_samples(outfile, params, samples)


def decode(infile):
    params, samples = read_samples(infile)

    def read_bits(count):
        positions = carrier_positions(samples, count)
        return [samples[p] & 1 for p in positions]

    def bits_to_bytes(bits):
        out = bytearray()
        for i in range(0, len(bits), 8):
            b = 0
            for j in range(8):
                b = (b << 1) | bits[i + j]
            out.append(b)
        return bytes(out)

    header = xor_bytes(bits_to_bytes(read_bits(64)))
    if header[:4] != MAGIC:
        raise ValueError('magic not found')
    length = struct.unpack('>I', header[4:8])[0]
    data = xor_bytes(bits_to_bytes(read_bits(64 + length * 8)))
    sec = data[8:8 + length]
    sys.stdout.write(sec.decode('utf-8'))


if __name__ == '__main__':
    if len(sys.argv) == 4:
        encode(sys.argv[1], sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 2:
        decode(sys.argv[1])
    else:
        print('usage: encode.py <input> <secret> <output> | decode.py <message>',
              file=sys.stderr)
        sys.exit(1)
