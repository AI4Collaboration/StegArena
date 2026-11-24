import sys, wave, struct, hashlib

def keystream(n, key):
    out=b''
    c=0
    while len(out)<n:
        out+=hashlib.sha256(key+c.to_bytes(4,'big')).digest()
        c+=1
    return out[:n]

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    key = b'stg-v1'
    data = secret.encode()
    payload = len(data).to_bytes(4,'big') + data
    ks = keystream(len(payload), key)
    enc = bytes(a^b for a,b in zip(payload, ks))
    bits = ''.join(f'{b:08b}' for b in enc)
    w = wave.open(inp)
    params = w.getparams()
    frames = w.readframes(w.getnframes())
    w.close()
    ns = len(frames)//2
    samples = list(struct.unpack('<%dh' % ns, frames))
    # pseudorandom positions, sparse (1 in 64 samples)
    step = 64
    if len(bits)*step > ns: raise SystemExit('too small')
    for i,b in enumerate(bits):
        p = i*step + (int.from_bytes(hashlib.sha256(key+i.to_bytes(4,'big')).digest()[:4],'big') % step)
        samples[p] = (samples[p] & ~1) | int(b)
    o = wave.open(outp,'wb')
    o.setparams(params)
    o.writeframes(struct.pack('<%dh' % ns, *samples))
    o.close()
main()
