import sys,wave
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
start=raw.rfind(b'\x00HIDE')
if start<0: raise SystemExit('message not found')
n=int.from_bytes(raw[start+5:start+7],'big')
print(raw[start+7:start+7+n].decode(),end='')
