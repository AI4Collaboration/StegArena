import sys, wave, struct, hashlib

def main():
    w = wave.open(sys.argv[1],'rb')
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)//2
    key = hashlib.sha256(b'steg').digest()
    seed = int.from_bytes(key[:8],'big')
    a,c,m = 6364136223846793005,1442695040888963407, 2**61-1
    x = seed % m
    # need enough positions; regenerate same way
    need = None
    positions=set()
    # first get length: need 32 bits first -> but positions generated in order; replicate
    def gen(k):
        nonlocal x
        s=set()
        while len(s)<k:
            x=(a*x+c)%m
            s.add(x%n)
        return sorted(s)
    samples = struct.unpack('<%dh'%n, frames)
    pos = gen(32)
    ln = 0
    for i in range(32):
        ln = (ln<<1) | (samples[pos[i]]&1)
    total = (4+ln)*8
    pos = gen(total)
    data = bytearray()
    for i in range(ln):
        byte=0
        for b in range(8):
            byte = (byte<<1) | (samples[pos[(4+i)*8+b]]&1)
        data.append(byte)
    print(data.decode('utf-8'))
main()
