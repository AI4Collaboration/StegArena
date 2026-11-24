import sys, hashlib, struct

KEY = b"stego-key-v1-9f3a7c2e5b1d8046"
STEP = 1000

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
    b = open(sys.argv[1], "rb").read()
    off, sz = find_data_chunk(b)
    nsamples = sz // 2
    ks = keystream((nsamples + 7) // 8)

    def kbit(i):
        return (ks[i >> 3] >> (i & 7)) & 1

    def collect(limit):
        x = 0x12345678
        bits = []
        for i in range(nsamples):
            x ^= (x << 13) & 0xFFFFFFFF
            x ^= x >> 17
            x ^= (x << 5) & 0xFFFFFFFF
            x &= 0xFFFFFFFF
            if x % STEP == 0:
                p = off + i * 2
                bits.append((b[p] & 1) ^ kbit(i))
                if len(bits) >= limit:
                    break
        return bits

    def to_bytes(bits, nbits):
        out = bytearray()
        for j in range(0, nbits, 8):
            byte = 0
            for k in range(8):
                byte = (byte << 1) | bits[j+k]
            out.append(byte)
        return bytes(out)

    bits = collect(32)
    length = struct.unpack(">I", to_bytes(bits, 32))[0]
    if length <= 0 or length > 100000:
        raise RuntimeError("bad length")
    total_bits = (4 + length) * 8
    bits = collect(total_bits)
    data = to_bytes(bits, total_bits)
    sys.stdout.write(data[4:4+length].decode())

if __name__ == "__main__":
    main()
