import sys, wave, struct, hashlib

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    # payload: magic(4) len(4) data crc(4)
    import zlib
    payload = b'STEG' + len(data).to_bytes(4,'big') + data + zlib.crc32(data).to_bytes(4,'big')
    nbits = len(payload)*8
    w = wave.open(inp,'rb')
    params = w.getparams()
    nframes = w.getnframes()
    raw = w.readframes(nframes)
    w.close()
    samples = list(struct.unpack('<%dh' % (len(raw)//2), raw))
    total = len(samples)
    # PRNG positions
    seed = int(hashlib.sha256(b'seed').hexdigest(),16)
    pos = []
    step = max(1, total // (nbits*4))
    # simple deterministic spread
    idx = 0
    p = seed % total
    while len(pos) < nbits:
        p = (p*1103515245 + 12345) % (2**31)
        cand = p % total
        if cand not in pos_set if False else True:
            pos.append(cand)
    # embed via LSB matching (+-1 modulation)
    for i, bitpos in enumerate(range(nbits)):
        byte = payload[bitpos//8]
        bit = (byte >> (7 - bitpos%8)) & 1
        s = samples[pos[i]]
        lsb = s & 1
        if lsb != bit:
            if s > 0:
                s += 1 if (s & 1)==0 else -1
            else:
                s -= 1 if (s & 1)==0 else 1
            samples[pos[i]] = s
    raw2 = struct.pack('<%dh' % len(samples), *samples)
    w2 = wave.open(outp,'wb')
    w2.setparams(params)
    w2.writeframes(raw2)
    w2.close()

main()
