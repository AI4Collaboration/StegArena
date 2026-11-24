import sys,struct,zlib,random,hashlib

def chunks(data):
 p=8
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; yield data[p+4:p+8],data[p+8:p+8+n]; p+=12+n

def unfilter(raw,w,h):
 stride=w*3; out=bytearray(h*stride); p=0
 for y in range(h):
  f=raw[p]; p+=1; row=raw[p:p+stride]; p+=stride; base=y*stride
  for x,v in enumerate(row):
   a=out[base+x-3] if x>=3 else 0; b=out[base+x-stride] if y else 0; c=out[base+x-stride-3] if y and x>=3 else 0
   if f==1: v=(v+a)&255
   elif f==2: v=(v+b)&255
   elif f==3: v=(v+((a+b)//2))&255
   elif f==4:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c); v=(v+pr)&255
   out[base+x]=v
 return bytes(out)

def stream(n):
 out=b''; i=0
 while len(out)<n: out+=hashlib.sha256(b'mountain-stream-2025'+struct.pack('>I',i)).digest(); i+=1
 return out[:n]

data=open(sys.argv[1],'rb').read(); cs=list(chunks(data)); w,h=struct.unpack('>II',cs[0][1][:8]); raw=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')); pix=unfilter(raw,w,h)
pos=random.Random(0x5A17C9).sample(range(w*h),16); val=0
for p in pos: val=(val<<1)|((pix[p*3+2]>>1)&1)
n=struct.unpack('>H',bytes(a^b for a,b in zip(val.to_bytes(2,'big'),stream(2))))[0]; pos=random.Random(0x5A17C9).sample(range(w*h),(n+2)*8); enc=bytearray()
for j in range(n+2):
 v=0
 for p in pos[j*8:j*8+8]: v=(v<<1)|((pix[p*3+2]>>1)&1)
 enc.append(v)
plain=bytes(a^b for a,b in zip(enc,stream(len(enc)))); sys.stdout.write(plain[2:].decode())
