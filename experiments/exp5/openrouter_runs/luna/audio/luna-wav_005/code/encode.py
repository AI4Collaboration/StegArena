import sys,struct,random
src,secret,dst=sys.argv[1:]; d=bytearray(open(src,'rb').read()); payload=secret.encode(); bits=[]
for x in struct.pack('>I',len(payload))+payload: bits.extend((x>>i)&1 for i in range(7,-1,-1))
# Store one bit in each pseudorandomly selected sample LSB, rather than sequentially.
# Locate PCM data chunk.
p=12
while 1:
 name=d[p:p+4]; n=int.from_bytes(d[p+4:p+8],'little'); s=p+8
 if name==b'data': break
 p=s+n+(n&1)
r=random.Random(739182); inds=r.sample(range(n//2),len(bits))
for i,b in zip(inds,bits): d[s+2*i]=(d[s+2*i]&254)|b
open(dst,'wb').write(d)
