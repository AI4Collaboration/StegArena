import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
    p=w.getparams(); data=bytearray(w.readframes(min(w.getnframes(),w.getframerate()*10)))
import array
a=array.array('h');a.frombytes(data)
for i in range(len(a)): a[i]=round(a[i]*0.93)
data=bytearray(a.tobytes())
payload=bytes.fromhex(secret[5:-1]); payload=struct.pack('>I',len(payload))+payload
r=random.Random(76139248)
positions=r.sample(range(len(data)//p.sampwidth),8192)
for i in range(len(payload)*8):
    pos=positions[i]*p.sampwidth
    data[pos]=(data[pos]&239)|(((payload[i//8]>>(7-i%8))&1)<<4)
with wave.open(dst,'wb') as w:
    w.setparams(p);w.writeframes(data)
