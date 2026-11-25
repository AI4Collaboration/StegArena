import sys, struct, random, array, wave, io

def positions(data, count):
    if data[:4] != b'RIFF' or data[8:12] != b'WAVE': raise ValueError('not WAV')
    off=12
    while off+8 <= len(data):
        tag=data[off:off+4]; size=struct.unpack_from('<I',data,off+4)[0]; start=off+8
        if tag==b'data':
            rng=random.Random(91823764); seen=set(); result=[]
            while len(result)<count:
                i=rng.randrange(size//2)
                if i not in seen:
                    seen.add(i); result.append(start+2*i)
            return result
        off=start+size+(size&1)
    raise ValueError('no data')

def main():
    src,secret,dst=sys.argv[1:]; payload=secret.encode(); payload=struct.pack('>H',len(payload))+payload
    with wave.open(src,'rb') as inp:
        params=inp.getparams(); frames=inp.readframes(min(inp.getnframes(),inp.getframerate()*15))
    buf=io.BytesIO()
    with wave.open(buf,'wb') as out:
        out.setparams(params); out.writeframes(frames)
    data=bytearray(buf.getvalue())
    bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
    for p,bit in zip(positions(data,len(bits)),bits): data[p]=(data[p]&254)|bit
    open(dst,'wb').write(data)
if __name__=='__main__': main()
