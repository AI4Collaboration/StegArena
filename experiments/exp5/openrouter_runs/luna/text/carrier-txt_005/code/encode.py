import sys,base64
src, secret, out=sys.argv[1:]
text=open(src,encoding='utf-8').read()
# XOR with fixed stream, base64 encoded opaque token hidden in HTML comment
raw=secret.encode(); key=b'expedition'
cipher=bytes(b^key[i%len(key)] for i,b in enumerate(raw))
token=base64.urlsafe_b64encode(cipher).decode().rstrip('=')
open(out,'w',encoding='utf-8').write(text+'\n<!-- '+token+' -->')
