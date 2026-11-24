import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
raw=bytes.fromhex(secret[5:-1]) if secret.startswith('flag{') and secret.endswith('}') else secret.encode()
payload=struct.pack('>H',len(raw))+raw
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
width=params.sampwidth
if width != 2: raise SystemExit('expected 16-bit PCM')
# Spread a tiny payload over a deterministic pseudorandom set of sample LSBs.
n=len(data)//2
r=random.Random(0x51A7E)
positions=r.sample(range(n),len(payload)*8)
bits=[(b>>(7-i%8))&1 for b in payload for i in range(8)]
for pos,bit in zip(positions,bits):
    j=pos*2
    v=data[j] | data[j+1]<<8
    v=(v & ~1)|bit
    data[j]=v&255; data[j+1]=v>>8
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(data)
