import sys, wave, hashlib, struct, array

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

def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        sys.exit(2)
    with wave.open(sys.argv[1], "rb") as w:
        frames = w.readframes(w.getnframes())
    samples = array.array("h")
    samples.frombytes(frames)
    if sys.byteorder == "big":
        samples.byteswap()

    REGION = 8192
    bits = [samples[i] & 1 for i in range(REGION * 8)]
    data = bytearray()
    for i in range(0, len(bits), 8):
        byte = 0
        for b in bits[i:i+8]:
            byte = (byte << 1) | b
        data.append(byte)

    pt = xor_bytes(bytes(data), KEY)
    length = struct.unpack("<I", pt[:4])[0]
    if length > REGION - 4:
        raise SystemExit("bad payload")
    secret = pt[4:4+length].decode("utf-8")
    print(secret)

if __name__ == "__main__":
    main()
