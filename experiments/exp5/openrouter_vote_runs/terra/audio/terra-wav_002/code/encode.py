import sys,struct,array

def load(path):
 b=bytearray(open(path,'rb').read()); p=12
 while p+8<=len(b):
  tag=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]
  if tag==b'data': return b,p+8,n
  p+=8+n+(n&1)
 raise ValueError('no data')
src,secret,dst=sys.argv[1:]; b,start,size=load(src)
payload=secret.encode(); payload=struct.pack('>H',len(payload))+payload
samples=array.array('h'); samples.frombytes(b[start:start+size]); block=16000
if len(payload)*8*block>len(samples): raise ValueError('payload too large')
for i in range(len(samples)):
 bit=(payload[(i//block)//8]>>(7-(i//block)%8))&1 if i//block<len(payload)*8 else 0
 samples[i]=round(samples[i]*(0.9501 if bit else 0.9499))
b[start:start+size]=samples.tobytes(); open(dst,'wb').write(b)
