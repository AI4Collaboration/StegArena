import sys, random, struct

def data_range(b):
    if b[:4] != b'RIFF' or b[8:12] != b'WAVE': raise ValueError('not WAV')
    i = 12
    while i + 8 <= len(b):
        tag = b[i:i+4]; n = struct.unpack_from('<I', b, i+4)[0]
        if tag == b'data': return i+8, min(n, len(b)-i-8)
        i += 8+n+(n&1)
    raise ValueError('missing data')

def positions(n):
    rng = random.Random(90214738746)
    seen = set()
    while True:
        p = rng.randrange(n)
        if p not in seen:
            seen.add(p); yield p

def main():
    b = bytearray(open(sys.argv[1], 'rb').read())
    s = sys.argv[2].encode('utf-8')
    if len(s)>65535: raise ValueError('message too long')
    payload = len(s).to_bytes(2,'big')+s
    start, size = data_range(b)
    if len(payload)*8 > size//2: raise ValueError('message too long')
    pp = positions(size//2)
    for byte in payload:
        for shift in range(7,-1,-1):
            i = start + 2*next(pp)
            b[i] = (b[i] & 254) | ((byte >> shift) & 1)
    with open(sys.argv[3], 'wb') as f: f.write(b)
if __name__ == '__main__': main()
