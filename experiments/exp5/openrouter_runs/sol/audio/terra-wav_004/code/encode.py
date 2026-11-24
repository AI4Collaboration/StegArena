import sys,wave,random,hashlib,struct

def positions(n,k):
    rng=random.Random(76239510481)
    seen=set(); out=[]
    while len(out)<k:
        p=rng.randrange(n)
        if p not in seen: seen.add(p); out.append(p)
    return out
def mask(n):
    return hashlib.shake_256(b'audio-dither-v1').digest(n)
def main():
    source,secret,target=sys.argv[1:]
    with wave.open(source,'rb') as w:
        params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
    if params.sampwidth != 2: raise ValueError('16-bit PCM required')
    noise=random.Random(437291)
    for j in range(min(65536,len(data)//2)):
        data[2*j]=(data[2*j]&254)|noise.getrandbits(1)
    raw=secret.encode(); raw=struct.pack('>I',len(raw))+raw
    payload=bytes(a^b for a,b in zip(raw,mask(len(raw))))
    for p,i in zip(positions(len(data)//2,len(payload)*8),range(len(payload)*8)):
        data[2*p]=(data[2*p]&254)|((payload[i//8]>>(i%8))&1)
    with wave.open(target,'wb') as w:
        w.setparams(params); w.writeframes(data)
if __name__=='__main__': main()
