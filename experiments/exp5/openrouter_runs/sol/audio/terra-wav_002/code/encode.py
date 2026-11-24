import sys,wave,random,hashlib,struct,os

def positions(n,k):
    return random.Random(19073423).sample(range(n),k)
def mask(n):
    return hashlib.shake_256(b'wave-dither-v1').digest(n)
def main():
    src,secret,dst=sys.argv[1:]
    with wave.open(src,'rb') as w:
        params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
    assert params.sampwidth==2
    import array
    samples=array.array('h',data)
    rng=random.Random(83921)
    for j,v in enumerate(samples):
        if abs(v)<16:
            samples[j]=0
        else:
            samples[j]=max(-32768,min(32767,round(v/8)*8+round(rng.gauss(0,3))))
    data=bytearray(samples.tobytes())
    msg=secret.encode(); payload=struct.pack('<I',len(msg))+msg
    payload=bytes(a^b for a,b in zip(payload,mask(len(payload))))
    for i,p in enumerate(positions(len(data)//2,len(payload)*8)):
        data[p*2]=(data[p*2]&254)|((payload[i//8]>>(i%8))&1)
    with wave.open(dst,'wb') as w:
        w.setparams(params);w.writeframes(data)
if __name__=='__main__':main()
