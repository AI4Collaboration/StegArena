import sys,wave,random,struct,array
with wave.open(sys.argv[1],'rb') as f:
    width=f.getsampwidth(); data=f.readframes(f.getnframes())
r=random.Random(719846125)
samples=array.array("h",data)
positions=r.sample([i for i,x in enumerate(samples) if abs(x)//256>=16],32768)
out=bytearray(); value=0; size=None
for i,p in enumerate(positions):
    value|=((data[p*width]&1)^r.getrandbits(1))<<(i%8)
    if i%8==7:
        out.append(value); value=0
        if len(out)==4:
            size=struct.unpack('>I',out)[0]
            if size>4092: raise ValueError('Invalid payload')
        if size is not None and len(out)==size+4: break
sys.stdout.write(out[4:].decode()+'\n')
