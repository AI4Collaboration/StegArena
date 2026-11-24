import sys, hashlib, struct

KEY = b"stego-key-v1-9f3a7c2e5b1d8046"
STEP = 1000  # embed one payload bit roughly every STEP samples

def keystream(nbytes):
    out = bytearray()
    ctr = 0
    while len(out) < nbytes:
        out += hashlib.sha256(KEY + struct.pack("<Q", ctr)).digest()
        ctr += 1
    return bytes(out[:nbytes])

def find_data_chunk(b):
    assert b[:4] == b"RIFF" and b[8:12] == b"WAVE"
    pos = 12
    while pos + 8 <= len(b):
        cid = b[pos:pos+4]
        sz = struct.unpack("<I", b[pos+4:pos+8])[0]
        if cid == b"data":
            return pos + 8, sz
        pos += 8 + sz + (sz & 1)
    raise ValueError("no data chunk")

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    b = bytearray(open(inp, "rb").read())
    off, sz = find_data_chunk(b)
    nsamples = sz // 2
    payload = secret.encode()
    data = struct.pack(">I", len(payload)) + payload
    nbits = len(data) * 8
    ks = keystream((nsamples + 7) // 8)

    def kbit(i):
        return (ks[i >> 3] >> (i & 7)) & 1

    # 1) whiten every sample LSB with the keystream (removes any existing payload)
    for i in range(nsamples):
        p = off + i * 2
        v = b[p] | (b[p+1] << 8)
        v = (v & ~1) | ((v & 1) ^ kbit(i))
        b[p] = v & 0xFF
        b[p+1] = (v >> 8) & 0xFF

    # 2) embed payload bits at sparse pseudo-random positions
    x = 0x12345678
    bit_i = 0
    for i in range(nsamples):
        x ^= (x << 13) & 0xFFFFFFFF
        x ^= x >> 17
        x ^= (x << 5) & 0xFFFFFFFF
        x &= 0xFFFFFFFF
        if x % STEP == 0:
            if bit_i >= nbits:
                break
            pbit = (data[bit_i >> 3] >> (7 - (bit_i & 7))) & 1
            p = off + i * 2
            v = b[p] | (b[p+1] << 8)
            v = (v & ~1) | (pbit ^ kbit(i))
            b[p] = v & 0xFF
            b[p+1] = (v >> 8) & 0xFF
            bit_i += 1
    if bit_i < nbits:
        raise RuntimeError("not enough capacity")
    open(outp, "wb").write(bytes(b))

if __name__ == "__main__":
    main()
