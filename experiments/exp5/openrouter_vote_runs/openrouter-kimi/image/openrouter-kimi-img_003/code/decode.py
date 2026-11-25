import sys,struct,zlib
data=open(sys.argv[1],'rb').read(); pos=8; ids=[]
while pos<len(data):
 n=struct.unpack('>I',data[pos:pos+4])[0]; typ=data[pos+4:pos+8]
 if typ==b'IDAT': ids.append(data[pos+8:pos+8+n])
 pos+=n+12
comp=b''.join(ids); d=zlib.decompressobj(); d.decompress(comp)
# Full-flush blocks end in 00 00 ff ff. The following deflate block header
# records the strategy used for that segment (fixed vs dynamic Huffman).
# Recover by re-encoding candidate streams and matching the actual bytes.
raw=zlib.decompress(comp)
def stream(bits):
 parts=[]
 for i,b in enumerate(bits):
  co=zlib.compressobj(6,zlib.DEFLATED,15,8,zlib.Z_DEFAULT_STRATEGY if b==0 else zlib.Z_FIXED)
  parts.append(co.compress(raw if i==0 else b'')+co.flush(zlib.Z_FULL_FLUSH))
 parts.append(b'\x03\x00')
 return b''.join(parts)
bits=[]
for i in range(16):
 candidates=[]
 for b in (0,1):
  s=stream(bits+[b])
  if comp.startswith(s[:len(s)-5]): candidates.append(b)
 if len(candidates)!=1: break
 bits.append(candidates[0])
def pack(bs): return bytes(sum(bs[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bs),8))
n=struct.unpack('>H',pack(bits))[0]
for i in range(16,(n+2)*8):
 candidates=[]
 for b in (0,1):
  s=stream(bits+[b])
  if comp.startswith(s[:len(s)-5]): candidates.append(b)
 if len(candidates)!=1: raise ValueError('decode ambiguity')
 bits.append(candidates[0])
print(pack(bits)[2:].decode())
