import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
payload=secret.encode()
bits=[]
for b in struct.pack('>H',len(payload))+payload:
    bits.extend((b>>i)&1 for i in range(8))
with wave.open(src,'rb') as w:
    params=w.getparams(); raw=bytearray(w.readframes(params.nframes))
if params.sampwidth!=2: raise ValueError('requires 16-bit PCM')
ns=len(raw)//2
# deterministic sparse, well-separated position list
r=random.Random(0x5147)
positions=sorted(r.sample(range(ns),ns))[:len(bits)]
for pos,bit in zip(positions,bits):
    off=pos*2
    x=struct.unpack_from('<h',raw,off)[0]
    if x&1 != bit:
        # minimal ±1 adjustment, avoid overflow
        x=x+1 if x<32767 else x-1
        struct.pack_into('<h',raw,off,x)
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(raw)
