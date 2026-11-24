import sys,struct,random,hashlib
from encode import data_chunk,stream

def main():
    raw=open(sys.argv[1],'rb').read(); off,size=data_chunk(raw)
    # sample() is dependent on requested count, so reconstruct positions using
    # a fixed permutation generator shared with encoder instead.
    rng=random.Random(0x37c5f144ba8025)
    positions=rng.sample(range(size//2),16)
    def get(pos):
        b=bytearray((len(pos)+7)//8)
        for i,p in enumerate(pos): b[i//8]|=(raw[off+2*p]&1)<<(7-i%8)
        return b
    head=get(positions); key=stream(2); n=int.from_bytes(bytes(a^b for a,b in zip(head,key)),'big')
    count=(n+10)*8
    if count>size//2: raise ValueError('invalid message length')
    positions=random.Random(0x37c5f144ba8025).sample(range(size//2),count)
    enc=get(positions); payload=bytes(a^b for a,b in zip(enc,stream(len(enc))))
    secret=payload[2:2+n]
    if payload[2+n:]!=hashlib.sha256(secret).digest()[:8]: raise ValueError('checksum mismatch')
    print(secret.decode('utf-8'))
if __name__=='__main__': main()
