import sys,wave,random
src,secret,dst=sys.argv[1:]
payload=secret.encode('utf8')
with wave.open(src,'rb') as w:
    params=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise SystemExit('16-bit PCM required')
# Use a key-independent deterministic pseudorandom set of audio sample positions.
nframes=params.nframes; nch=params.nchannels; ns=nframes*nch
bits=[(b >> k)&1 for b in payload for k in range(7,-1,-1)]
if len(bits)>ns: raise SystemExit('carrier too short')
r=random.Random(0x51A7E)
pos=sorted(r.sample(range(ns),len(bits)))
for i,b in zip(pos,bits):
    j=i*2
    v=raw[j] | raw[j+1]<<8
    v=(v & 0xfffe)|b
    raw[j]=v&255; raw[j+1]=(v>>8)&255
with wave.open(dst,'wb') as w:
    w.setparams(params);w.writeframes(raw)
