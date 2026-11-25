import sys,wave,hashlib,random,struct,array

def main():
    src,secret,out=sys.argv[1:]
    with wave.open(src,'rb') as w:
        params=w.getparams();data=bytearray(w.readframes(w.getnframes()))
    samples=array.array('h',data)
    noise=random.Random(555332)
    for i in range(len(samples)):
        samples[i]=max(-32768,min(32767,samples[i]+noise.choice((-1,0,0,0,1))))
    data=bytearray(samples.tobytes())
    p=secret.encode();msg=struct.pack('>H',len(p))+p
    mask=hashlib.shake_256(b'audio-dither-v2').digest(len(msg))
    msg=bytes(a^b for a,b in zip(msg,mask))
    rng=random.Random(913572119)
    used=set()
    for i in range(len(msg)*8):
        pos=rng.randrange(len(data)//2)
        while pos in used:pos=rng.randrange(len(data)//2)
        used.add(pos)
        data[2*pos]=(data[2*pos]&254)|((msg[i//8]>>(7-i%8))&1)
    with wave.open(out,'wb') as w:w.setparams(params);w.writeframes(data)
if __name__=='__main__':main()
