import sys,struct,random,re,zlib
from common import *
src,secret,dest=sys.argv[1:]
if re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret): payload=b'\x01'+bytes.fromhex(secret[5:-1])
else: payload=b'\x00'+zlib.compress(secret.encode())
data=struct.pack('>H',len(payload))+payload
w,h,chunks,raw=load(src); stride=w*3; count=len(data)*8
if count>h: raise ValueError('message too long')
rows=random.Random(29341255019).sample(range(h),count); edits={y:(data[k//8]>>(7-k%8))&1 for k,y in enumerate(rows)}
prev=bytearray(stride)
for y in range(h):
 off=y*(stride+1); t=raw[off]; row=unfilter(raw[off+1:off+1+stride],prev,t)
 if y in edits and t%2!=edits[y]:
  options=[v for v in range(5) if v%2==edits[y]]
  trials=[(filterrow(row,prev,v),v) for v in options]
  buf,newtype=min(trials,key=lambda x:sum(min(v,256-v) for v in x[0]))
  raw[off]=newtype; raw[off+1:off+1+stride]=buf
 prev=row
save(dest,chunks,raw)
