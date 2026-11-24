import sys,wave,random,struct,zlib

def locations(n):
    return random.Random(38295812).sample(range(n),8192)

def main():
    source,secret,out=sys.argv[1:]
    with wave.open(source,'rb') as w:
        params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
    assert params.sampwidth==2
    raw=secret.encode(); payload=struct.pack('>H',len(raw))+raw+struct.pack('>I',zlib.crc32(raw))
    assert len(payload)*8<=8192
    loc=locations(len(data)//2)
    for i in range(len(payload)*8):
        p=2*loc[i]; bit=(payload[i//8]>>(7-i%8))&1
        data[p]=(data[p]&254)|bit
    with wave.open(out,'wb') as w:
        w.setparams(params);w.writeframes(data)
if __name__=='__main__': main()
