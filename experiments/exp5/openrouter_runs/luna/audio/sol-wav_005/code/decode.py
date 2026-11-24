import sys,wave,struct
with wave.open(sys.argv[1],'rb') as w:
 raw=w.readframes(w.getnframes()); n=len(raw)//2
 def rb(i,count):
  return sum((struct.unpack_from('<h',raw,2*((i*8+k)*n//(count*8)))[0]&1)<<k for k in range(8))
 for length in range(1,10000):
  count=4+length
  if int.from_bytes(bytes(rb(i,count) for i in range(4)),'big')==length:
   print(bytes(rb(i,count) for i in range(4,count)).decode()); break
 else: raise ValueError('payload missing')
