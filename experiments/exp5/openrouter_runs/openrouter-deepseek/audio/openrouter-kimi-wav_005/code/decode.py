import sys, struct, random, zlib

SEED = 0x5EED_1234_ABCD_0001
REPEAT = 21
MAGIC = b"STG1"

def find_data(data):
    pos = 12
    while pos + 8 <= len(data):
        cid = data[pos:pos+4]
        sz = struct.unpack('<I', data[pos+4:pos+8])[0]
        if cid == b'data':
            return pos + 8, sz
        pos += 8 + sz + (sz & 1)
    raise ValueError("no data chunk")

def positions(nsamples, count):
    rng = random.Random(SEED)
    return rng.sample(range(nsamples), count)

def main():
    data = open(sys.argv[1], 'rb').read()
    off, sz = find_data(data)
    nsamples = sz // 2
    # read enough bits for header first
    hdr_bits = (len(MAGIC) + 4) * 8
    need = hdr_bits * REPEAT
    pos = positions(nsamples, max(need, 1))
    def read_bits(nbits, poslist):
        out = []
        for k in range(nbits):
            ones = 0
            for r in range(REPEAT):
                p = poslist[k*REPEAT + r]
                idx = off + 2*p
                v = data[idx] | (data[idx+1] << 8)
                ones += (v & 1)
            out.append(1 if ones * 2 > REPEAT else 0)
        return out
    def bits_to_bytes(bits):
        res = bytearray()
        for i in range(0, len(bits), 8):
            b = 0
            for j in range(8):
                b = (b << 1) | bits[i+j]
            res.append(b)
        return bytes(res)
    hdr = bits_to_bytes(read_bits(hdr_bits, pos))
    if hdr[:4] != MAGIC:
        raise SystemExit("no message found")
    length = struct.unpack('<I', hdr[4:8])[0]
    total_bits = (len(MAGIC) + 4 + length + 4) * 8
    pos = positions(nsamples, total_bits * REPEAT)
    payload = bits_to_bytes(read_bits(total_bits, pos))
    body = payload[:8+length]
    crc = struct.unpack('<I', payload[8+length:12+length])[0]
    if zlib.crc32(body) & 0xffffffff != crc:
        raise SystemExit("crc mismatch")
    sys.stdout.write(body[8:8+length].decode())

if __name__ == '__main__':
    main()
