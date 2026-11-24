import sys,wave,random,hashlib,struct,os

def positions(n,k):
    return random.Random(917240813).sample(range(n),8192)[:k]
def mask(n):
    return hashlib.shake_256(b'audio-dither-v1').digest(n)
def main():
    src,secret,dst=sys.argv[1:]
    with wave.open(src,'rb') as w:
        params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
    import array
    samples=array.array('h',data)
    rng=random.Random(583148)
    for i,v in enumerate(samples):
        samples[i]=max(-32768,min(32767,v+rng.randrange(-4,5)))
    data=bytearray(samples.tobytes())
    payload=secret.encode(); payload=struct.pack('>I',len(payload))+payload
    payload=bytes(a^b for a,b in zip(payload,mask(len(payload))))
    for p,i in zip(positions(len(data)//params.sampwidth,len(payload)*8),range(len(payload)*8)):
        j=p*params.sampwidth
        data[j]=(data[j]&254)|((payload[i//8]>>(7-i%8))&1)
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(data)
if __name__=='__main__':main()
