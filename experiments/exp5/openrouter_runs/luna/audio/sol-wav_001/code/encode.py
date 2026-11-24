import sys,wave,random,hashlib
src,msg,dst=sys.argv[1:]
raw=bytearray(open(src,'rb').read())
with wave.open(src,'rb') as w: params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
# payload framing and deterministic scattered positions
b=msg.encode(); payload=len(b).to_bytes(2,'big')+b
bits=[(x>>i)&1 for x in payload for i in range(7,-1,-1)]
# signed 16bit PCM; alter the low bit in one sample each
seed=int.from_bytes(hashlib.sha256(b'gentle audio').digest()[:8],'big'); r=random.Random(seed)
# sample slots (not bytes) from signal
slots=list(range(len(data)//2)); r.shuffle(slots)
if len(bits)>len(slots): raise SystemExit('too large')
for bit,idx in zip(bits,slots):
 p=idx*2; v=int.from_bytes(data[p:p+2],'little',signed=True)
 if v&1 != bit:
  v += 1 if v<32767 else -1
 data[p:p+2]=int(v).to_bytes(2,'little',signed=True)
with wave.open(dst,'wb') as w: w.setparams(params); w.writeframes(data)
