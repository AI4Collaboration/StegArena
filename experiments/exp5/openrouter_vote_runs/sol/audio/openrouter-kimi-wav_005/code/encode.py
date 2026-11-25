import sys,wave,hashlib,random,struct

def positions(n,k):
    r=random.Random(948270132); seen=set(); out=[]
    while len(out)<k:
        p=r.randrange(n)
        if p not in seen: seen.add(p); out.append(p)
    return out

def main():
    src,secret,dst=sys.argv[1:]
    with wave.open(src,'rb') as w:
        params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
    if params.sampwidth!=2: raise ValueError('16-bit PCM required')
    raw=secret.encode(); payload=struct.pack('>H',len(raw))+raw+hashlib.sha256(raw).digest()[:8]
    for pos,i in zip(positions(len(data)//2,len(payload)*8),range(len(payload)*8)):
        data[2*pos]=(data[2*pos]&254)|((payload[i//8]>>(7-i%8))&1)
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(data)
if __name__=='__main__': main()
