import sys, wave, struct, hashlib

def main():
    f = sys.argv[1]
    w = wave.open(f, 'rb')
    params = w.getparams()
    sw, nf = params.sampwidth, params.nframes
    data = w.readframes(nf)
    w.close()
    fmt = {1:'b',2:'h',4:'i'}[sw]
    samples = struct.unpack('<%d%s' % (len(data)//sw, fmt), data)
    n = len(samples)
    key = hashlib.sha256(b'stego-key-v1').digest()
    x = int.from_bytes(key,'big')
    used = set()
    def nextpos():
        nonlocal x
        while True:
            x = (x * 6364136223846793005 + 1442695040888963407) % (2**64)
            p = x % n
            if p in used: continue
            used.add(p); return p
    def readbits(k):
        bits = ''
        while len(bits) < k:
            bits += str(samples[nextpos()] & 1)
        return bits
    def readbytes(k):
        bits = readbits(k*8)
        return bytes(int(bits[i*8:(i+1)*8],2) for i in range(k))
    magic = readbytes(4)
    assert magic == b'STEG', magic
    ln = int.from_bytes(readbytes(2),'big')
    print(readbytes(ln).decode())

main()
