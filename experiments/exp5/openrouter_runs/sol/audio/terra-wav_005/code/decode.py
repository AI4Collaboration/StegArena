import sys,wave,random,struct,zlib

def main():
    with wave.open(sys.argv[1],'rb') as w:data=w.readframes(w.getnframes())
    pos=random.Random(0x431d9e287bf6510a).sample(range(len(data)//2),8192)
    out=bytearray(1024)
    for i,p in enumerate(pos):out[i//8]|=(data[2*p]&1)<<(7-i%8)
    n=struct.unpack('>H',out[:2])[0]; raw=bytes(out[2:n+2])
    assert zlib.crc32(raw)==struct.unpack('>I',out[n+2:n+6])[0]
    print(raw.decode())
if __name__=='__main__':main()
