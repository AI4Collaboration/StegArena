import sys,zlib,numpy as np
from PIL import Image
from scipy.fft import dctn
im=np.asarray(Image.open(sys.argv[1]).convert('RGB'),dtype=np.float64)
y=0.299*im[:,:,0]+0.587*im[:,:,1]+0.114*im[:,:,2]
h,w=y.shape; h-=h%8; w-=w%8
b=y[:h,:w].reshape(h//8,8,w//8,8).transpose(0,2,1,3)
c=dctn(b,axes=(-2,-1),norm='ortho')
pairs=[((2,3),(3,2)),((1,4),(4,1)),((2,4),(4,2)),((3,4),(4,3))]
vals=[]
for p in pairs:
    a,z=p; vals.append((c[:,:,a[0],a[1]]-c[:,:,z[0],z[1]]).ravel())
bits=(np.stack(vals,axis=1).ravel()>0).astype(np.uint8)
data=np.packbits(bits).tobytes()
n=int.from_bytes(data[:2],'big')
if n>10000 or len(data)<6+n: raise SystemExit('no valid message')
payload=data[:2+n]; crc=data[2+n:6+n]
if zlib.crc32(payload).to_bytes(4,'big')!=crc: raise SystemExit('invalid message')
sys.stdout.write(payload[2:].decode())
