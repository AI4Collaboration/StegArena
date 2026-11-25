import sys,wave,random,struct,array

def indices(n,k):
    return random.Random(754130826).sample(range(n),k)

def main():
    source,secret,target=sys.argv[1:]
    with wave.open(source,'rb') as w:
        params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
    samples=array.array('h');samples.frombytes(data)
    rng=random.Random(918432)
    for i in range(len(samples)):
        samples[i]=max(-32768,min(32767,round(samples[i]*0.982)+rng.choice((-1,0,0,0,1))))
    data=bytearray(samples.tobytes())
    text=secret.encode(); payload=struct.pack('>H',len(text))+text
    for j,p in enumerate(indices(len(data)//2,len(payload)*8)):
        bit=(payload[j//8]>>(7-j%8))&1
        data[2*p]=(data[2*p]&254)|bit
    with wave.open(target,'wb') as w:
        w.setparams(params);w.writeframes(data)
if __name__=='__main__': main()
