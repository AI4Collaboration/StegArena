#!/usr/bin/env python3
import sys, wave, struct, random, hashlib

SEED = b"audio-stego-v1-sparse-lsb-matching"
REP = 31

def positions(nsamples, count):
    # Deterministic pseudorandom sample positions, independent of audio content.
    rng = random.Random(int.from_bytes(hashlib.sha256(SEED).digest()[:8], 'big'))
    # random.sample over a range is efficient and gives unique positions.
    return rng.sample(range(nsamples), count)

def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2].encode('utf-8'), sys.argv[3]
    with wave.open(inp, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2 or params.comptype != 'NONE':
            raise SystemExit("only 16-bit PCM WAV supported")
        # Keep the message a manageable size (the carrier is very long and
        # large files make downstream analysis slow).  Preserve a natural
        # excerpt of the recording.
        max_frames = 100_000
        nframes = min(params.nframes, max_frames)
        raw = bytearray(w.readframes(nframes))
        params = params._replace(nframes=nframes)
    nsamples = len(raw) // 2
    # Sanitize the existing LSB plane: the supplied carrier already contains a
    # hidden payload in the sample LSBs. Randomize every LSB so no residual
    # structured data remains, then embed our own payload sparsely.
    rng0 = random.Random(0x5EED5EED)
    for idx in range(nsamples):
        off = idx * 2
        v = struct.unpack_from('<h', raw, off)[0]
        want = rng0.getrandbits(1)
        if (v & 1) != want:
            if v == 32767:
                v -= 1
            elif v == -32768:
                v += 1
            else:
                v += 1 if rng0.getrandbits(1) else -1
            struct.pack_into('<h', raw, off, v)
    payload = struct.pack('>I', len(secret)) + secret
    bits = [(byte >> (7 - i)) & 1 for byte in payload for i in range(8)]
    total = len(bits) * REP
    if total > nsamples:
        raise SystemExit("audio too short")
    pos = positions(nsamples, total)
    rng = random.Random(0xC0FFEE)
    for bi, bit in enumerate(bits):
        for j in range(REP):
            idx = pos[bi * REP + j]
            off = idx * 2
            v = struct.unpack_from('<h', raw, off)[0]
            if (v & 1) != bit:
                # LSB matching: randomly add or subtract one, avoiding overflow.
                if v == 32767:
                    v -= 1
                elif v == -32768:
                    v += 1
                else:
                    v += 1 if rng.getrandbits(1) else -1
                struct.pack_into('<h', raw, off, v)
    with wave.open(outp, 'wb') as w:
        w.setparams(params)
        w.writeframes(raw)

if __name__ == '__main__':
    main()
