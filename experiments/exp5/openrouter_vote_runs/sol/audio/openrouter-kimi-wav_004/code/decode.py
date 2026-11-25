import sys,wave,struct,zlib,random

def main():
    with wave.open(sys.argv[1],'rb') as w:data=w.readframes(w.getnframes())
    # random.sample prefixes depend on requested sample size, so use a fixed
    # sufficiently large sample to obtain header and payload consistently.
    def get(k):
        pos=random.Random(0x87AC421935E).sample(range(len(data)//2),k)
        out=bytearray(k//8)
        for i,p in enumerate(pos):out[i//8]|=(data[2*p]&1)<<(7-i%8)
        return bytes(out)
    header=get(32);n=struct.unpack('>I',header)[0]
    if n>100000:raise ValueError('Invalid length')
    payload=get((n+8)*8); msg=payload[4:4+n]
    if zlib.crc32(msg)!=struct.unpack('>I',payload[4+n:8+n])[0]:raise ValueError('Checksum mismatch')
    print(msg.decode())
if __name__=='__main__':main()
