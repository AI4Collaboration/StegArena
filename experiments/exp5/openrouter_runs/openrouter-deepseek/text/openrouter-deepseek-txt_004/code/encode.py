import sys

ZW0 = "\u200b"  # bit 0
ZW1 = "\u200c"  # bit 1
MAGIC = b"STG1"


def to_bits(data: bytes):
    bits = []
    for b in data:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    return bits


def main():
    src, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    cover = open(src, encoding="utf-8").read()
    payload = MAGIC + len(secret.encode("utf-8")).to_bytes(2, "big") + secret.encode("utf-8")
    bits = to_bits(payload)
    # Build output: distribute zero-width chars between cover characters.
    chars = list(cover)
    n = len(chars)
    # number of gaps = n+1 (including before first char)
    gaps = n + 1
    per = [0] * gaps
    for i in range(len(bits)):
        per[i % gaps] += 1
    out_parts = []
    bi = 0
    for g in range(gaps):
        for _ in range(per[g]):
            out_parts.append(ZW1 if bits[bi] else ZW0)
            bi += 1
        if g < n:
            out_parts.append(chars[g])
    open(out, "w", encoding="utf-8", newline="").write("".join(out_parts))


if __name__ == "__main__":
    main()
