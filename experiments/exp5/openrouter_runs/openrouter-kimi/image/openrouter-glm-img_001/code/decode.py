import sys,struct
d=open(sys.argv[1],'rb').read(); p=8; plte=None
while p<len(d):
 n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]; v=d[p+8:p+8+n]; p+=n+12
 if t==b'PLTE': plte=v
colors=[tuple(plte[i:i+3]) for i in range(0,len(plte),3)]; canonical=sorted(colors); avail=canonical[:]; digits=[0]*257
for k in range(256,1,-1):
 c=colors[256-k]; j=avail.index(c); digits[k]=j; avail.pop(j)
n=0
for k in range(2,257): n=n*k+digits[k]
payload=n.to_bytes(80,'big'); assert payload[:4]==b'PAL1'
print(payload[5:5+payload[4]].decode())
