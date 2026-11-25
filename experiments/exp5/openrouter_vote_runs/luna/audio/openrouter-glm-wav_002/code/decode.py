import sys,struct,random
b=open(sys.argv[1],'rb').read(); i=12;off=size=None
while i+8<=len(b):
 tag=b[i:i+4];n=struct.unpack_from('<I',b,i+4)[0]
 if tag==b'data':off=i+8;size=n;break
 i+=8+n+(n&1)
if off is None:raise SystemExit('no audio data')
count=size//2
# Determine byte length, reading header first 16 bits
r=random.Random(39484722); perm=r.sample(range(count),count); positions=perm[:16]
def extract(pos):
 j=off+pos*2;return b[j]&1
n=0
for p in positions:n=(n<<1)|extract(p)
positions=perm[:16+n*8]
out=bytearray()
for q in range(0,n*8,8):
 v=0
 for p in positions[16+q:16+q+8]:v=(v<<1)|extract(p)
 out.append(v)
print(out.decode(),end='')
