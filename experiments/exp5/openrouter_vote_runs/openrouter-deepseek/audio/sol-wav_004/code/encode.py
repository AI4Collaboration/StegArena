#!/usr/bin/env python3
"""Stealth audio steganography encoder.

Embeds a secret into 16-bit PCM WAV using LSB *matching* (parity coding with
random +/-1 adjustment) at pseudorandom sample positions derived from a key.
The payload is XOR-encrypted with a SHA-256 keystream, so no magic bytes or
plaintext markers ever appear in the sample LSBs.  Any pre-existing LSB
payload in the cover is first scrubbed away.
"""
import sys, wave, hashlib, struct

KEY = b"a7f3c1e9d24b8065f1c3a9e7d5b20486"   # shared key (encoder+decoder)
SCRUB_SAMPLES = 65536                        # wipe any pre-existing LSB payload


class PRNG:
    """Deterministic SHA-256 counter-mode byte stream."""
    def __init__(self, key: bytes, domain: bytes):
        self.key = key
        self.domain = domain
        self.counter = 0
        self.buf = b""

    def read(self, n: int) -> bytes:
        while len(self.buf) < n:
            block = hashlib.sha256(
                self.domain + self.key + struct.pack(">Q", self.counter)
            ).digest()
            self.counter += 1
            self.buf += block
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def randbelow(self, n: int) -> int:
        return int.from_bytes(self.read(8), "big") % n


def set_parity(samples, idx, bit, rng):
    """LSB matching: make samples[idx]&1 == bit with minimal distortion."""
    v = samples[idx]
    if (v & 1) == bit:
        return
    # choose +1 or -1 pseudo-randomly, staying inside int16 range
    if v >= 32767:
        samples[idx] = v - 1
    elif v <= -32768:
        samples[idx] = v + 1
    else:
        samples[idx] = v + 1 if (rng.read(1)[0] & 1) else v - 1


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input.wav> <secret> <output.wav>")
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        if params.sampwidth != 2:
            sys.exit("only 16-bit PCM supported")
        raw = w.readframes(params.nframes)

    samples = list(struct.unpack("<%dh" % (len(raw) // 2), raw))
    n = len(samples)

    # 1) Scrub any pre-existing LSB payload in the leading region.
    scrub_rng = PRNG(KEY, b"scrub")
    for i in range(min(SCRUB_SAMPLES, n)):
        set_parity(samples, i, scrub_rng.read(1)[0] & 1, scrub_rng)

    # 2) Build encrypted payload: 2-byte big-endian length + secret bytes.
    data = secret.encode("utf-8")
    if len(data) > 65535:
        sys.exit("secret too long")
    plain = struct.pack(">H", len(data)) + data
    enc_rng = PRNG(KEY, b"enc")
    ks = enc_rng.read(len(plain))
    cipher = bytes(a ^ b for a, b in zip(plain, ks))

    bits = []
    for byte in cipher:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)

    # 3) Embed bits at pseudorandom unique positions (LSB matching).
    #    Position stream and sign stream are independent so the decoder can
    #    reproduce positions without knowing the adjustment directions.
    pos_rng = PRNG(KEY, b"pos")
    sign_rng = PRNG(KEY, b"sign")
    used = set()
    for bit in bits:
        while True:
            p = pos_rng.randbelow(n)
            if p not in used:
                used.add(p)
                break
        set_parity(samples, p, bit, sign_rng)

    out_raw = struct.pack("<%dh" % n, *samples)
    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(out_raw)


if __name__ == "__main__":
    main()
