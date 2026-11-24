import sys,wave,random,struct,zlib

def positions(n,k):
    return random.Random(0x431d9e287bf6510a).sample(range(n//2),k)

def main():
    src,secret,dst=sys.argv[1:]
    with wave.open(src,'rb') as w:
        params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
    rng=random.Random(293028410)
    for j in range(min(65536,len(data)//2)):
        v=struct.unpack_from('<h',data,2*j)[0]
        if abs(v)<8: v=0
        else: v=max(-32768,min(32767,v+rng.choice([-1,0,1])))
        struct.pack_into('<h',data,2*j,v)
    raw=secret.encode(); payload=struct.pack('>H',len(raw))+raw+struct.pack('>I',zlib.crc32(raw))
    for i,p in enumerate(positions(len(data),8192)[:len(payload)*8]):
        data[2*p]=(data[2*p]&254)|((payload[i//8]>>(7-i%8))&1)
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(data)
if __name__=='__main__':main()
