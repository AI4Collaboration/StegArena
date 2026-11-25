#!/usr/bin/env python3
import sys,struct

def main():
 data=open(sys.argv[1],'rb').read(); p=8; sizes=[]
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; t=data[p+4:p+8]; p+=n+12
  if t==b'IDAT': sizes.append(n)
  elif t==b'IEND': break
 bits=[n&1 for n in sizes[:-1]]
 def val(pos,n):
  v=0
  for b in bits[pos:pos+n]: v=(v<<1)|b
  return v
 assert val(0,32)==int.from_bytes(b'STGW','big'); n=val(32,16)
 print(bytes(val(48+i*8,8) for i in range(n)).decode())
if __name__=='__main__': main()
