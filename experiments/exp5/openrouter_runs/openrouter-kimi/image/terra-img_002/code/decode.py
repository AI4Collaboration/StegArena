import sys,struct,zlib,hashlib,random
exec(open('/workspace/code/encode.py').read().split("secret=sys.argv[2]")[0])
data=open(sys.argv[1],'rb').read(); w,h,nc,pix=pixels(data)
pos=list(range(w*h*nc)); random.Random(0x51A7).shuffle(pos)
def get(n):
 return bytes(sum((pix[pos[i*8+j]]&1)<<(7-j) for j in range(8)) for i in range(n))
head=get(5); assert head[:3]==b'QC1'; n=struct.unpack('>H',head[3:])[0]
pos=pos[40:]; body=get(n+8); msg=crypt(body[:n]); assert hashlib.sha256(msg).digest()[:8]==body[n:]
sys.stdout.write(msg.decode())
