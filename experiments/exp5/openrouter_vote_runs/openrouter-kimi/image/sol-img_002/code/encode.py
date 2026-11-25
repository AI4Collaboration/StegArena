import sys,struct,binascii

def chunk(t,v):return struct.pack('>I',len(v))+t+v+struct.pack('>I',binascii.crc32(t+v)&0xffffffff)
def main():
 d=open(sys.argv[1],'rb').read();o=8;idat=b'';other=[]
 while o<len(d):
  n=struct.unpack('>I',d[o:o+4])[0];t=d[o+4:o+8];v=d[o+8:o+8+n];o+=n+12
  if t==b'IDAT':idat+=v
  elif t not in (b'IEND',):other.append((t,v))
 s=sys.argv[2].encode();data=struct.pack('>I',len(s))+s;bits=[(x>>i)&1 for x in data for i in range(7,-1,-1)]
 out=b'\x89PNG\r\n\x1a\n'
 for t,v in other:out+=chunk(t,v)
 p=0
 for b in bits:
  n=1024+b;out+=chunk(b'IDAT',idat[p:p+n]);p+=n
 if p<len(idat):out+=chunk(b'IDAT',idat[p:])
 out+=chunk(b'IEND',b'');open(sys.argv[3],'wb').write(out)
main()
