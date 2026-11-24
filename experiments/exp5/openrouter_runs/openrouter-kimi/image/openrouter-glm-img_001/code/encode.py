import sys,struct,zlib
from collections import Counter

def parse(d):
 p=8; cs=[]
 while p<len(d):
  n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]; v=d[p+8:p+8+n]; cs.append((t,v)); p+=n+12
 return cs

def pixels(cs):
 ih=cs[0][1]; w,h,bd,ct,_,_,inter=struct.unpack('>IIBBBBB',ih); assert bd==8 and ct in (2,6) and inter==0
 bpp=3 if ct==2 else 4; stride=w*bpp; raw=zlib.decompress(b''.join(v for t,v in cs if t==b'IDAT')); rows=[]; prev=bytearray(stride); p=0
 for y in range(h):
  ft=raw[p]; p+=1; cur=bytearray(raw[p:p+stride]); p+=stride
  for x in range(stride):
   a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if ft==1: cur[x]=(cur[x]+a)&255
   elif ft==2: cur[x]=(cur[x]+b)&255
   elif ft==3: cur[x]=(cur[x]+((a+b)//2))&255
   elif ft==4:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
    cur[x]=(cur[x]+pr)&255
  rows.append(cur); prev=cur
 return w,h,bpp,rows

def cut(boxes,n):
 while len(boxes)<n:
  bi=max(range(len(boxes)),key=lambda i:max(max(c[k] for c in boxes[i])-min(c[k] for c in boxes[i]) for k in range(3))*len(boxes[i]))
  box=boxes.pop(bi)
  if len(box)<2: boxes.append(box); break
  k=max(range(3),key=lambda k:max(c[k] for c in box)-min(c[k] for c in box)); box.sort(key=lambda c:c[k]); mid=len(box)//2
  boxes.extend((box[:mid],box[mid:]))
 return boxes

def main(inp,secret,out):
 d=open(inp,'rb').read(); cs=parse(d); w,h,bpp,rows=pixels(cs)
 cnt=Counter()
 for row in rows:
  for x in range(0,len(row),bpp): cnt[(row[x]>>3,row[x+1]>>3,row[x+2]>>3)]+=1
 colors=list(cnt); boxes=cut([colors],256); pal=[]
 for box in boxes:
  pal.append(tuple(sum(c[k]*cnt[c] for c in box)//sum(cnt[c] for c in box) for k in range(3)))
 pal=sorted(set(pal))
 while len(pal)<256: pal.append((len(pal),len(pal),len(pal)))
 pal=pal[:256]; cache={}; inds=[]
 for row in rows:
  ir=bytearray(w)
  for x in range(w):
   q=(row[x*bpp]>>3,row[x*bpp+1]>>3,row[x*bpp+2]>>3)
   if q not in cache:
    r,g,b=q; cache[q]=min(range(256),key=lambda i:(pal[i][0]-(r*8+4))**2+(pal[i][1]-(g*8+4))**2+(pal[i][2]-(b*8+4))**2)
   ir[x]=cache[q]
  inds.append(ir)
 msg=secret.encode(); payload=b'PAL1'+bytes([len(msg)])+msg; payload+=bytes(80-len(payload)); n=int.from_bytes(payload,'big'); digits=[0]*257
 for k in range(256,1,-1): n,digits[k]=divmod(n,k)
 assert n==0
 avail=list(range(256)); perm=[]
 for k in range(256,1,-1): perm.append(avail.pop(digits[k]))
 perm.append(avail[0]); remap=[0]*256
 for new,old in enumerate(perm): remap[old]=new
 plte=b''.join(bytes(pal[i]) for i in perm); raw=b''.join(b'\0'+bytes(remap[i] for i in r) for r in inds)
 def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 ih=struct.pack('>IIBBBBB',w,h,8,3,0,0,0)
 open(out,'wb').write(d[:8]+chunk(b'IHDR',ih)+chunk(b'PLTE',plte)+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
if __name__=='__main__': main(sys.argv[1],sys.argv[2],sys.argv[3])
