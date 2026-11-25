import sys,struct,zlib,random

def chunks(data):
 p=8
 while p<len(data):
  n=int.from_bytes(data[p:p+4],'big'); yield data[p+4:p+8],data[p+8:p+8+n];p+=n+12

def pack(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
def main():
 src,secret,dst=sys.argv[1:]; cs=list(chunks(open(src,'rb').read())); raw=bytearray(zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')))
 payload=len(secret.encode()).to_bytes(2,'big')+secret.encode()
 for i,p in enumerate(random.Random(4927813).sample(range(len(raw)),len(payload)*8)):
  raw[p]=(raw[p]&254)|((payload[i//8]>>(7-i%8))&1)
 compressed=zlib.compress(raw,6);out=b'\x89PNG\r\n\x1a\n'; added=False
 for t,d in cs:
  if t==b'IDAT':
   if not added:
    for p in range(0,len(compressed),65536):out+=pack(t,compressed[p:p+65536])
    added=True
  else:out+=pack(t,d)
 open(dst,'wb').write(out)
if __name__=='__main__':main()
