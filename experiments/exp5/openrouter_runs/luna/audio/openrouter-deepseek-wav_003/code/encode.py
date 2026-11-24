import sys,wave,struct,hashlib
src,secret,dst=sys.argv[1:]
payload=secret.encode('utf-8')
# Fixed framing and integrity check
body=b'STG1'+struct.pack('>H',len(payload))+payload+hashlib.sha256(payload).digest()[:8]
bits=[(x>>(7-i))&1 for x in body for i in range(8)]
with wave.open(src,'rb') as r:
 params=r.getparams(); raw=bytearray(r.readframes(r.getnframes()))
 if params.sampwidth!=2: raise SystemExit('requires 16-bit PCM')
 n=len(raw)//2
 # One bit per sample, distributed uniformly over the full recording.
 for j,b in enumerate(bits):
  idx=(j*n)//len(bits)
  v=struct.unpack_from('<H',raw,idx*2)[0]
  struct.pack_into('<H',raw,idx*2,(v&0xfffe)|b)
 with wave.open(dst,'wb') as w:
  w.setparams(params);w.writeframes(raw)
