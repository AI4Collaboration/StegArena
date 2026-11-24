import sys,struct,zlib
data=open(sys.argv[1],'rb').read(); pos=8; ids=[]
while pos<len(data):
 n=struct.unpack('>I',data[pos:pos+4])[0]; typ=data[pos+4:pos+8]
 if typ==b'IDAT': ids.append(data[pos+8:pos+8+n])
 pos+=n+12
raw=zlib.decompress(b''.join(ids)); w,h=struct.unpack('>II',data[16:24]); stride=w*3
def get(n):
 vals=[]
 for i in range(n*8):
  row=i//stride; col=i%stride
  vals.append((raw[row*(stride+1)+1+col]&2)>>1)
 return bytes(sum(vals[j+k]<<(7-k) for k in range(8)) for j in range(0,len(vals),8))
n=int.from_bytes(get(2),'big'); sys.stdout.write(get(2+n)[2:].decode())
