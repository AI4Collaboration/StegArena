import sys,wave
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
if p.sampwidth != 2: raise SystemExit('16-bit PCM required')
# Hide in the existing trailing zero padding, preserving all earlier audio samples.
message=b'\x00HIDE'+len(secret.encode()).to_bytes(2,'big')+secret.encode()+b'\x00'
trailing=len(raw)-len(raw.rstrip(b'\x00'))
if len(message)>trailing: raise SystemExit('not enough padding')
start=len(raw)-trailing
raw[start:start+len(message)]=message
with wave.open(dst,'wb') as w: w.setparams(p); w.writeframes(raw)
