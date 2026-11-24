import sys,wave,hashlib,random,struct

def locations(n,k):
    return random.Random(724951803).sample(range(n),k)
def mask(n):
    return hashlib.shake_256(b'wave-dither-v1').digest(n)

def main():
    src,secret,out=sys.argv[1:]
    with wave.open(src,'rb') as w:
        params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
    assert params.sampwidth==2
    raw=secret.encode(); raw=struct.pack('>I',len(raw))+raw
    raw=bytes(a^b for a,b in zip(raw,mask(len(raw))))
    for p,i in zip(locations(len(data)//2,8192),range(len(raw)*8)):
        data[2*p]=(data[2*p]&254)|((raw[i//8]>>(i%8))&1)
    with wave.open(out,'wb') as w:
        w.setparams(params); w.writeframes(data)
if __name__=='__main__':main()
