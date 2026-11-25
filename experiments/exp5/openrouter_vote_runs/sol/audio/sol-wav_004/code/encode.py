import sys,wave,random,hashlib,struct

def positions(n,k):
    rng=random.Random(781592404)
    seen=set()
    out=[]
    while len(out)<k:
        p=rng.randrange(n)
        if p not in seen:
            seen.add(p); out.append(p)
    return out

def mask(n):
    return hashlib.shake_256(b'audio-quantization-v1').digest(n)

def main():
    src,secret,dst=sys.argv[1:]
    with wave.open(src,'rb') as w:
        params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
    assert params.sampwidth==2
    # Use a short excerpt, retaining original PCM fidelity.
    data=data[params.framerate*params.nchannels*2*30:params.framerate*params.nchannels*2*40]
    raw=secret.encode(); payload=struct.pack('>I',len(raw))+raw
    payload=bytes(a^b for a,b in zip(payload,mask(len(payload))))
    for pos,bit in zip(positions(len(data)//2,len(payload)*8),(b>>i&1 for b in payload for i in range(8))):
        data[2*pos]=(data[2*pos]&254)|bit
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(data)
if __name__=='__main__':main()
