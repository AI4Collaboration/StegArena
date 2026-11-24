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
    # deterministic sparse pseudorandom positions
    return rng.sample(range(nsamples), count)

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = bytearray(open(inp, 'rb').read())
    off, sz = find_data(data)
    nsamples = sz // 2
    payload = MAGIC + struct.pack('<I', len(secret)) + secret.encode() 
    payload += struct.pack('<I', zlib.crc32(payload) & 0xffffffff)
    bits = []
    for b in payload:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    total = len(bits) * REPEAT
    if total > nsamples:
        raise ValueError("file too small")
    pos = positions(nsamples, total)
    for k, bit in enumerate(bits):
        for r in range(REPEAT):
            p = pos[k*REPEAT + r]
            idx = off + 2*p
            v = data[idx] | (data[idx+1] << 8)
            if (v & 1) != bit:
                v = (v & ~1) | bit
                data[idx] = v & 0xff
                data[idx+1] = (v >> 8) & 0xff
    open(outp, 'wb').write(bytes(data))

if __name__ == '__main__':
    main()
