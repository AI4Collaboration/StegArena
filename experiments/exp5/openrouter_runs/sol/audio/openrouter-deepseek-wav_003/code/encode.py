import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
payload=secret.encode(); payload=struct.pack('>I',len(payload))+payload
positions=random.Random(867452019).sample(range(len(data)//params.sampwidth), 32768)
for i in range(len(payload)*8):
    pos=positions[i]*params.sampwidth
    data[pos]=(data[pos]&254)|((payload[i//8]>>(7-i%8))&1)
with wave.open(dst,'wb') as w:
    w.setparams(params);w.writeframes(data)
