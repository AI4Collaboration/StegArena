import sys,struct,zlib
b=open(sys.argv[1],'rb').read(); p=b.rfind(b'PTL1')
if p<0: raise SystemExit('not found')
n=struct.unpack('>I',b[p+4:p+8])[0]; c=b[p+8:p+8+n]; key=b'png-tail-v1'; raw=bytes(v^key[i%len(key)] for i,v in enumerate(c))
if struct.unpack('>I',b[p+8+n:p+12+n])[0]!=zlib.crc32(raw): raise SystemExit('corrupt')
print(raw.decode(),end='')
