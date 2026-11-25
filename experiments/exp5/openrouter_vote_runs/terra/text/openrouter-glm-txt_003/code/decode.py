import sys,zlib
s=open(sys.argv[1],encoding='utf8').read();r=0;k=0
for i,c in enumerate(s):
 if c not in '，。、' or i+1==len(s):continue
 if s[i+1:i+3]=='\n\n':continue
 if k<264:
  if s[i+1]=='\n':r|=1<<k
  k+=1
if k<264:raise ValueError(k)
p=r.to_bytes(33,'big')
if p[0]==1:secret=b'flag{'+p[1:].hex().encode()+b'}'
else:secret=zlib.decompress(p[1:p[0]-1])
sys.stdout.buffer.write(secret+b'\n')
