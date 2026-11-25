import sys,struct,zlib,re
from common import *
src,secret,dest=sys.argv[1:]
if re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret): payload=b'\x01'+bytes.fromhex(secret[5:-1])
else: payload=b'\x00'+zlib.compress(secret.encode())
data=struct.pack('>H',len(payload))+payload; n=len(data)*2
w,h,chunks,raw=load(src); stride=w*3; idx=positions(w,h,n*15); edits={}; prev=bytearray(stride); rows=[]
for y in range(h):
 off=y*(stride+1); prev=unfilter(raw[off+1:off+1+stride],prev,raw[off]); rows.append(prev)
for k in range(n):
 target=(data[k//2]>>(4 if k%2==0 else 0))&15; syndrome=0
 for j,p in enumerate(idx[k*15:k*15+15],1):
  if rows[p//stride][p%stride]&1: syndrome^=j
 diff=target^syndrome
 if diff:
  pos=idx[k*15+diff-1]; edits.setdefault(pos//stride,[]).append(pos%stride)
prev=bytearray(stride); prevnew=prev
for y,row in enumerate(rows):
 off=y*(stride+1); t=raw[off]; new=row[:]
 for x in edits.get(y,[]): new[x]^=1
 if y in edits or y-1 in edits: raw[off+1:off+1+stride]=filterrow(new,prevnew,t)
 prev=row; prevnew=new
save(dest,chunks,raw)
