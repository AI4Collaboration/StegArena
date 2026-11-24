import sys,wave,random,hashlib,struct

def indices(n,count):
    return random.Random(19475813).sample(range(n),count)

def mask(n):
    return hashlib.shake_256(b'audio-frame-whitening-v1').digest(n)

def main():
    src,secret,out=sys.argv[1:]
    with wave.open(src,'rb') as w:
        params=w.getparams(); audio=bytearray(w.readframes(w.getnframes()))
    # Scrub pre-existing low-bit metadata in the source.
    rng=random.Random(873105)
    for i in range(min(65536,len(audio)//params.sampwidth)):
        j=i*params.sampwidth
        audio[j]=(audio[j]&254)|rng.getrandbits(1)
    raw=secret.encode(); raw=struct.pack('<I',len(raw))+raw
    payload=bytes(a^b for a,b in zip(raw,mask(len(raw))))
    for pos,k in zip(indices(len(audio)//params.sampwidth,len(payload)*8),range(len(payload)*8)):
        idx=pos*params.sampwidth
        audio[idx]=(audio[idx]&254)|((payload[k//8]>>(k%8))&1)
    with wave.open(out,'wb') as w:
        w.setparams(params);w.writeframes(audio)
if __name__=='__main__': main()
