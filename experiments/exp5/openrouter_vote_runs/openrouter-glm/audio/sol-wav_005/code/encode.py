import sys, wave, struct, hashlib

def main():
    inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    nch, sw, fr, nf = params.nchannels, params.sampwidth, params.framerate, params.nframes
    data = w.readframes(nf)
    w.close()
    fmt = {1:'b',2:'h',4:'i'}[sw]
    samples = list(struct.unpack('<%d%s' % (len(data)//sw, fmt), data))
    n = len(samples)
    # payload: magic(4) + len(2) + secret
    payload = b'STEG' + len(secret).to_bytes(2,'big') + secret
    bits = ''.join(format(b,'08b') for b in payload)
    # deterministic pseudorandom positions from key
    key = hashlib.sha256(b'stego-key-v1').digest()
    positions = []
    x = int.from_bytes(key,'big')
    used = set()
    while len(positions) < len(bits):
        x = (x * 6364136223846793005 + 1442695040888963407) % (2**64)
        p = x % n
        if p in used: continue
        used.add(p); positions.append(p)
    for bit, p in zip(bits, positions):
        s = samples[p]
        samples[p] = (s & ~1) | int(bit)
    outdata = struct.pack('<%d%s' % (len(samples), fmt), *samples)
    wo = wave.open(out, 'wb')
    wo.setparams((nch, sw, fr, len(samples), 'NONE', 'not compressed'))
    wo.writeframes(outdata)
    wo.close()

main()
