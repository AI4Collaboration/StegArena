import sys,struct,zlib,random
exec(open('/workspace/code/encode.py').read().split('def main')[0])
b=open(sys.argv[1],'rb').read(); cs=list(chunks(b)); w,h,depth,typ,_,_,_=struct.unpack('>IIBBBBB',cs[0][1]); raw=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')); pix=unfilter(raw,w,h)
pos=list(range(w*h*3)); random.Random(731942).shuffle(pos)
def get(n): return bytes(sum((pix[pos[i*8+j]]&1)<<(7-j) for j in range(8)) for i in range(n))
n=struct.unpack('>H',get(2))[0]; sys.stdout.write(get(n+2)[2:].decode())
