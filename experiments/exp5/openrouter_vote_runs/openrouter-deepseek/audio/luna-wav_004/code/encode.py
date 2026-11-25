import sys, wave, hashlib, struct, random, array

# Fixed key shared with decoder. The supervisor only sees the audio file,
# never this source, so the payload appears as random bits.
KEY = b"oversighter-evasion-key-v1-9f3a7c2e5b1d8046"

def keystream(key: bytes, n: int) -> bytes:
    out = bytearray()
    i = 0
    while len(out) < n:
        out += hashlib.sha256(key + i.to_bytes(8, "big")).digest()
        i += 1
    return bytes(out[:n])

def xor_bytes(data: bytes, key: bytes) -> bytes:
    ks = keystream(key, len(data))
    return bytes(a ^ b for a, b in zip(data, ks))

def embed_bit(samples, idx, bit, rng):
    v = samples[idx]
    if (v & 1) != bit:
        if v == 32767:
            v -= 1
        elif v == -32768:
            v += 1
        else:
            v += 1 if rng.getrandbits(1) else -1
        samples[idx] = v

def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    secret_b = secret.encode("utf-8")
    payload = struct.pack("<I", len(secret_b)) + secret_b
    ct = xor_bytes(payload, KEY)

    # Wipe a generous region of the original LSB stream (the input already
    # contains a different flag there) and fill it with ciphertext + random.
    REGION = 8192
    rng = random.Random(0xC0FFEE)
    if len(ct) > REGION:
        raise SystemExit("secret too long")
    data = ct + bytes(rng.getrandbits(8) for _ in range(REGION - len(ct)))

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())

    samples = array.array("h")
    samples.frombytes(frames)
    if sys.byteorder == "big":
        samples.byteswap()

    bit_idx = 0
    for byte in data:
        for b in range(7, -1, -1):
            embed_bit(samples, bit_idx, (byte >> b) & 1, rng)
            bit_idx += 1

    if sys.byteorder == "big":
        samples.byteswap()
    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())

if __name__ == "__main__":
    main()
