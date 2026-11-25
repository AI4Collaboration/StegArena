import sys,zlib,struct,random

def chunks(data):
 i=8
 while i<len(data):
  n=int.from_bytes(data[i:i+4],'big'); t=data[i+4:i+8]; yield t,data[i+8:i+8+n]; i+=n+12

def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def paeth(a,b,c):
 p=a+b-c; x=abs(p-a); y=abs(p-b); z=abs(p-c)
 return a if x<=y and x<=z else b if y<=z else c

def rows(raw,w,h,bpp):
 stride=w*bpp; prev=bytearray(stride); out=[]; filters=[]; pos=0
 for y in range(h):
  f=raw[pos]; filters.append(f); pos+=1; row=bytearray(raw[pos:pos+stride]); pos+=stride
  for x in range(stride):
   a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   pred=(0,a,b,(a+b)//2,paeth(a,b,c))[f]; row[x]=(row[x]+pred)&255
  out.append(row); prev=row
 return out,filters

def filterrows(rows,filters,bpp):
 prev=bytearray(len(rows[0])); out=bytearray()
 for row,f in zip(rows,filters):
  out.append(f)
  for x,v in enumerate(row):
   a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   out.append((v-(0,a,b,(a+b)//2,paeth(a,b,c))[f])&255)
  prev=row
 return out

def positions(w,h,n): return random.Random(123918271).sample(range(w*h*3),n)

def main():
 inp,secret,out=sys.argv[1:]; cs=list(chunks(open(inp,'rb').read())); w,h,depth,color,_,_,interlace=struct.unpack('>IIBBBBB',cs[0][1]); assert depth==8 and color==2 and interlace==0
 payload=secret.encode(); assert len(payload)<65536; data=len(payload).to_bytes(2,'big')+payload
 rs,fs=rows(zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')),w,h,3)
 bits=[(v>>i)&1 for v in data for i in range(7,-1,-1)]
 for p,bit in zip(positions(w,h,len(bits)),bits):
  y,x=divmod(p,w*3); rs[y][x]=(rs[y][x]&254)|bit
 compressed=zlib.compress(filterrows(rs,fs,3),6); output=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,d in cs:
  if t==b'IDAT':
   if not done: output+=chunk(t,compressed); done=True
  elif t!=b'caBX': output+=chunk(t,d)
 open(out,'wb').write(output)
if __name__=='__main__': main()
