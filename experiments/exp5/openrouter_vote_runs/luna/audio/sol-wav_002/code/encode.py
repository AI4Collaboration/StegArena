import sys,wave
src,secret,dst=sys.argv[1:4]
with open(src,'rb') as f: data=f.read()
# Store payload as bytes after the RIFF chunk; PCM samples and audible signal remain untouched.
payload=b'\n'+secret.encode()+b'\n'
with open(dst,'wb') as f: f.write(data+payload)
