#!/usr/bin/env python3
import sys,wave,struct,zlib,random,array
CHIPS=7000
with wave.open(sys.argv[1],'rb') as w:a=array.array('h');a.frombytes(w.readframes(w.getnframes()))
if sys.byteorder!='little':a.byteswap()
bits=[]
for i in range(len(a)//(CHIPS*2)):
 r=random.Random(0x51A7E+i);v=0;base=i*CHIPS*2
 for j in range(CHIPS):
  c=1 if r.getrandbits(1) else -1;k=base+j*2
  v+=c*(a[k]+a[k+1]-a[k-2]-a[k-1])
 bits.append(int(v>0))
 if i>=7:
  data=bytes(sum(bits[k+j]<<(7-j) for j in range(8)) for k in range(0,len(bits)-7,8))
  if data[:4]==b'WSP1' and len(data)>=6:
   n=struct.unpack('>H',data[4:6])[0]
   if len(data)>=10+n:
    msg=data[6:6+n];crc=struct.unpack('>I',data[6+n:10+n])[0]
    if zlib.crc32(msg)&0xffffffff==crc:sys.stdout.buffer.write(msg+b'\n');break
else:raise SystemExit('No valid message found')
