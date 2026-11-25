import sys,wave,random,struct

def positions(n,count):
    rng=random.Random(7291643805)
    seen=set()
    while len(seen)<count:
        p=rng.randrange(n)
        if p not in seen:
            seen.add(p)
            yield p

def main():
    source,secret,dest=sys.argv[1:]
    with wave.open(source,'rb') as w:
        params=w.getparams(); audio=bytearray(w.readframes(w.getnframes()))
    if params.sampwidth!=2: raise ValueError('16 bit PCM required')
    # Apply a very low level triangular dither before embedding.
    import array
    samples=array.array('h'); samples.frombytes(audio)
    noise=random.Random(194872)
    for i in range(len(samples)):
        samples[i]=max(-32768,min(32767,samples[i]+noise.randrange(2)-noise.randrange(2)))
    audio=bytearray(samples.tobytes())
    data=secret.encode('utf-8'); data=struct.pack('>I',len(data))+data
    for p,k in zip(positions(len(audio)//2,len(data)*8),( (b>>s)&1 for b in data for s in range(7,-1,-1))):
        audio[p*2]=(audio[p*2]&254)|k
    with wave.open(dest,'wb') as w:
        w.setparams(params); w.writeframes(audio)
if __name__=='__main__': main()
