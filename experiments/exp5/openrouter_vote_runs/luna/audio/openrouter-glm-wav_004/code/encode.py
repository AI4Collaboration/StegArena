import sys, wave, struct
src, secret, dst=sys.argv[1:]
with open(src,'rb') as f: data=f.read()
# Store payload in an ordinary RIFF INFO comment chunk. Preserve all original audio bytes.
payload=secret.encode('utf-8')+b'\0'
info=b'INFO'+b'ICMT'+struct.pack('<I',len(payload))+payload
if len(payload)&1: info+=b'\0'
chunk=b'LIST'+struct.pack('<I',len(info))+info
if data[:4]!=b'RIFF' or data[8:12]!=b'WAVE': raise SystemExit('not RIFF/WAVE')
out=data+chunk
out=out[:4]+struct.pack('<I',len(out)-8)+out[8:]
with open(dst,'wb') as f:f.write(out)
