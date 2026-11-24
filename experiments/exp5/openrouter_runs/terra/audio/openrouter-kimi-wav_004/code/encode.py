import sys, wave, random, struct

def main():
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    if len(payload)>65535: raise ValueError('secret too long')
    data = struct.pack('>H',len(payload))+payload
    with wave.open(src,'rb') as w:
        params=w.getparams(); samples=bytearray(w.readframes(w.getnframes()))
    if params.sampwidth != 2: raise ValueError('expected 16-bit PCM')
    count=len(samples)//2
    nbits=len(data)*8
    if nbits>count: raise ValueError('message too long')
    rng=random.Random(0x9ac71b3d02ef)
    seen=set(); positions=[]
    while len(positions)<nbits:
        p=rng.randrange(count)
        if p not in seen: seen.add(p); positions.append(p)
    for i,pos in enumerate(positions):
        bit=(data[i//8]>>(7-i%8))&1
        j=pos*2
        samples[j]=(samples[j]&254)|bit
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(samples)
if __name__=='__main__': main()
