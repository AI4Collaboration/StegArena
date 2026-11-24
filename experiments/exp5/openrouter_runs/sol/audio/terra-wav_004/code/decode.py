import sys,wave,random,hashlib,struct
from encode import positions

def main():
    with wave.open(sys.argv[1],'rb') as w: data=w.readframes(w.getnframes())
    n=len(data)//2
    def read(k):
        pos=positions(n,k*8)
        out=bytearray(k)
        for i,p in enumerate(pos): out[i//8]|=(data[p*2]&1)<<(i%8)
        return bytes(a^b for a,b in zip(out,hashlib.shake_256(b'audio-dither-v1').digest(k)))
    length=struct.unpack('>I',read(4))[0]
    if length>100000: raise ValueError('invalid length')
    sys.stdout.write(read(length+4)[4:].decode())
if __name__=='__main__': main()
