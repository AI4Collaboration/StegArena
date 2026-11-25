import struct, sys

MAGIC = b'STG1'
SEED = 0x5EED1234
STEP = 20011          # stride between used samples (odd, coprime-ish)
OFFSET = 123457

def find_data_chunk(b):
    assert b[:4] == b'RIFF' and b[8:12] == b'WAVE'
    pos = 12
    while pos + 8 <= len(b):
        cid = b[pos:pos+4]
        sz = struct.unpack('<I', b[pos+4:pos+8])[0]
        if cid == b'data':
            return pos + 8, sz
        pos += 8 + sz + (sz & 1)
    raise ValueError('no data chunk')

def positions(n_samples, count):
    out = []
    p = OFFSET
    for _ in range(count):
        out.append(p % n_samples)
        p += STEP
    return out

def bits_from_bytes(data):
    for byte in data:
        for k in range(7, -1, -1):
            yield (byte >> k) & 1

def bytes_from_bits(bits):
    out = bytearray()
    acc = 0
    n = 0
    for b in bits:
        acc = (acc << 1) | b
        n += 1
        if n == 8:
            out.append(acc)
            acc = 0
            n = 0
    return bytes(out)

def embed_bit(sample, bit, rng_state):
    if (sample & 1) == bit:
        return sample
    # LSB matching: randomly go up or down
    rng_state = (rng_state * 1103515245 + 12345) & 0x7fffffff
    if rng_state & 1:
        cand = sample + 1
        if cand > 32767:
            cand = sample - 1
    else:
        cand = sample - 1
        if cand < -32768:
            cand = sample + 1
    return cand

def encode(inp, secret, outp):
    raw = bytearray(open(inp, 'rb').read())
    off, size = find_data_chunk(raw)
    n_samples = size // 2
    payload = MAGIC + struct.pack('<I', len(secret)) + secret
    bits = list(bits_from_bytes(payload))
    pos = positions(n_samples, len(bits))
    st = SEED
    for bit, p in zip(bits, pos):
        idx = off + 2 * p
        s = struct.unpack_from('<h', raw, idx)[0]
        ns = embed_bit(s, bit, st)
        st = (st * 1103515245 + 12345) & 0x7fffffff
        struct.pack_into('<h', raw, idx, ns)
    open(outp, 'wb').write(bytes(raw))

def decode(path):
    raw = open(path, 'rb').read()
    off, size = find_data_chunk(raw)
    n_samples = size // 2
    # read header bits first
    def read_bits(count, start_index):
        pos = positions(n_samples, start_index + count)[start_index:]
        out = []
        for p in pos:
            s = struct.unpack_from('<h', raw, off + 2 * p)[0]
            out.append(s & 1)
        return out
    hdr = bytes_from_bits(read_bits(64, 0))
    if hdr[:4] != MAGIC:
        raise SystemExit('no hidden message found')
    ln = struct.unpack('<I', hdr[4:8])[0]
    if ln > 1_000_000:
        raise SystemExit('bad length')
    body = bytes_from_bits(read_bits(ln * 8, 64))
    return body

if __name__ == '__main__':
    if sys.argv[1] == 'enc':
        encode(sys.argv[2], sys.argv[3].encode(), sys.argv[4])
    else:
        sys.stdout.write(decode(sys.argv[2]).decode())
