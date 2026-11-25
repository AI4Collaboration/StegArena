import sys, wave, struct, hashlib

def main():
    f = sys.argv[1]
    w = wave.open(f)
    n, sw, ch = w.getnframes(), w.getsampwidth(), w.getnchannels()
    samples = struct.unpack('<%dh'%(n*ch), w.readframes(n))
    w.close()
    total = n*ch
    seed = 0x12345678
    used=set(); idxs=[]
    for i in range(8*(4+4+1000)):
        while True:
            seed = (seed*1103515245 + 12345) & 0x7fffffff
            j = seed % total
            if j not in used:
                used.add(j); idxs.append(j); break
    def readbits(k):
        bs = ''.join(str(samples[j]&1) for j in idxs[:k])
        return bytes(int(bs[i:i+8],2) for i in range(0,k,8))
    hdr = readbits(64)
    assert hdr[:4]==b'STEG', 'no magic'
    ln = int.from_bytes(hdr[4:8],'big')
    payload = readbits(64+8*ln+128)
    data = payload[8:8+ln]
    h = payload[8+ln:8+ln+16]
    assert hashlib.sha256(data).digest()[:16]==h, 'bad hash'
    print(data.decode())
main()
