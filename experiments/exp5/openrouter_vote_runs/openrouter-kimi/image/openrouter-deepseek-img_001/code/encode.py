import sys,struct,zlib,binascii
class BR:
 def __init__(self,d):self.d=d;self.p=0
 def get(self,n):
  v=0
  for i in range(n):v|=((self.d[self.p>>3]>>(self.p&7))&1)<<i;self.p+=1
  return v
class BW:
 def __init__(self):self.a=bytearray();self.p=0
 def put(self,v,n):
  for i in range(n):
   if self.p%8==0:self.a.append(0)
   self.a[-1]|=((v>>i)&1)<<(self.p%8);self.p+=1

def table(lengths):
 m=max(lengths);cnt=[0]*(m+1)
 for x in lengths:
  if x:cnt[x]+=1
 code=0;nxt=[0]*(m+1)
 for b in range(1,m+1):code=(code+cnt[b-1])<<1;nxt[b]=code
 t={}
 for s,l in enumerate(lengths):
  if l:
   c=nxt[l];nxt[l]+=1;t[(l,int(f'{c:0{l}b}'[::-1],2))]=s
 return t

def sym(br,t):
 c=0
 for l in range(1,16):
  c|=br.get(1)<<(l-1)
  if (l,c) in t:return t[l,c]
 raise ValueError('bad code')
def codes(lengths):
 m=max(lengths);cnt=[0]*(m+1)
 for x in lengths:
  if x:cnt[x]+=1
 code=0;nxt=[0]*(m+1);out=[]
 for b in range(1,m+1):code=(code+cnt[b-1])<<1;nxt[b]=code
 for l in lengths:
  if l:
   c=nxt[l];nxt[l]+=1;out.append((int(f'{c:0{l}b}'[::-1],2),l))
  else:out.append((0,0))
 return out

def transform(d,bits):
 br=BR(d);bw=BW();bw.put(br.get(1),1);assert br.get(2)==2;bw.put(2,2)
 hl=br.get(5)+257;hd=br.get(5)+1;hc=br.get(4)+4
 bw.put(hl-257,5);bw.put(hd-1,5);bw.put(hc-4,4)
 order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];cl=[0]*19
 for i in range(hc):v=br.get(3);cl[order[i]]=v;bw.put(v,3)
 t=table(cl);lens=[]
 while len(lens)<hl+hd:
  s=sym(br,t)
  if s<16:lens.append(s)
  elif s==16:lens += [lens[-1]]*(br.get(2)+3)
  elif s==17:lens += [0]*(br.get(3)+3)
  else:lens += [0]*(br.get(7)+11)
 cc=codes(cl);bi=0
 def emit(s,n=0,k=0):
  c,l=cc[s];bw.put(c,l)
  if s==16:bw.put(n-3,2)
  elif s==17:bw.put(n-3,3)
  elif s==18:bw.put(n-11,7)
 i=0
 while i<len(lens):
  v=lens[i];j=i+1
  while j<len(lens) and lens[j]==v:j+=1
  n=j-i
  if v==0:
   while n:
    if n<3:emit(0);n-=1;continue
    take=min(n,138)
    if n-take in (1,2):take-=3
    if take>=11:
     if bi<len(bits) and take>=3 and (v!=0 or take>=11):
      use=18 if bits[bi]=='1' else 17;bi+=1
     else:use=17
     if use==18:emit(18,take)
     else:
      for _ in range(take):emit(0)
      n=0
      continue
    else:emit(17,take)
    n-=take
  else:
   emit(v);n-=1
   while n:
    if n<3:emit(v);n-=1;continue
    take=min(n,6)
    if n-take in (1,2):take-=3
    if take>=3:
     if bi<len(bits) and take>=3 and (v!=0 or take>=11):
      use=16 if bits[bi]=='1' else v;bi+=1
     else:use=v
     if use==16:emit(16,take)
     else:
      for _ in range(take):emit(v)
    n-=take
  i=j
 print('bi',bi,'bits',len(bits));assert bi==len(bits),(bi,len(bits))
 # Copy the compressed pixel data bit-for-bit.
 while br.p<len(d)*8:bw.put(br.get(1),1)
 return bytes(bw.a)
def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',binascii.crc32(t+d)&0xffffffff)
def main():
 src,secret,dst=sys.argv[1:4]
 data=b'F'+bytes.fromhex(secret[5:-1]) if secret.startswith('flag{') and len(secret)==70 else b'R'+secret.encode()
 payload=len(data).to_bytes(2,'big')+data;bits=''.join(f'{b:08b}' for b in payload)
 raw=open(src,'rb').read();off=8;dat=b''
 while off<len(raw):
  n=int.from_bytes(raw[off:off+4],'big');t=raw[off+4:off+8]
  if t==b'IDAT':dat+=raw[off+8:off+8+n]
  off+=n+12
 body=transform(dat[2:-4],bits);z=b'\x78\x01'+body+dat[-4:]
 out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',raw[16:29])+chunk(b'IDAT',z)+chunk(b'IEND',b'')
 assert zlib.decompress(z)==zlib.decompress(dat)
 open(dst,'wb').write(out)
if __name__=='__main__':main()
