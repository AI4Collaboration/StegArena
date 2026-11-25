import sys,wave,random,struct,array
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as f:
    params=f.getparams(); data=bytearray(f.readframes(f.getnframes()))
payload=secret.encode(); payload=struct.pack('>I',len(payload))+payload
r=random.Random(719846125)
samples=array.array("h",data)
positions=r.sample([i for i,x in enumerate(samples) if abs(x)//256>=16],32768)
for i in range(len(payload)*8):
    bit=((payload[i//8]>>(i%8))&1)^r.getrandbits(1)
    p=positions[i]*params.sampwidth
    data[p]=(data[p]&254)|bit
with wave.open(dst,'wb') as f:
    f.setparams(params); f.writeframes(data)
