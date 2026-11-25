import sys,hashlib,zlib,struct
sys.path.insert(0,'/workspace/code')
from encode import chunks,unfilter
data=open(sys.argv[1],'rb').read(); cs=list(chunks(data)); w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',cs[0][1]); channels=3 if color==2 else 4
pix=unfilter(zlib.decompress(b''.join(b for t,b in cs if t==b'IDAT')),w,h,channels,w*channels)
seed=b'7f3a9c1e-sparse-image-channel-v1'; used=set(); bits=[]; i=0; total=None
while total is None or len(bits)<total:
    d=hashlib.sha256(seed+i.to_bytes(4,'big')).digest(); pos=int.from_bytes(d[:8],'big')%(w*h); ch=d[8]%3
    if (pos,ch) in used: continue
    used.add((pos,ch)); bits.append(str(pix[pos*channels+ch]&1)); i+=1
    if len(bits)==16: total=16+(int(''.join(bits),2)+4)*8
raw=int(''.join(bits),2).to_bytes(total//8,'big'); n=int.from_bytes(raw[:2],'big'); msg=raw[2:2+n]
assert hashlib.sha256(msg).digest()[:4]==raw[2+n:6+n]
print(msg.decode())
