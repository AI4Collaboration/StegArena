import sys, wave, random, struct, zlib

def positions(n, k):
    rng = random.Random(0x91ab4982d3)
    seen = set()
    while len(seen) < k:
        p = rng.randrange(n)
        if p not in seen:
            seen.add(p)
            yield p

def main():
    src, secret, dest = sys.argv[1:]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        data = bytearray(w.readframes(w.getnframes()))
    msg = secret.encode()
    payload = struct.pack('>I',len(msg)) + msg + struct.pack('>I',zlib.crc32(msg))
    # Modify only the least significant bit of sparse PCM samples.
    for p, bit in zip(positions(len(data)//params.sampwidth, len(payload)*8), ( (v>>i)&1 for v in payload for i in range(8))):
        j = p*params.sampwidth
        data[j] = (data[j]&254)|bit
    with wave.open(dest, 'wb') as w:
        w.setparams(params)
        w.writeframes(data)
if __name__=='__main__': main()
