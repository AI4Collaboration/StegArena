import sys,struct,random,math
sys.path.insert(0,'/workspace/code'); from encode import readpng,dct
w,h,bpp,rows=readpng(sys.argv[1]); blocks=[(x,y) for y in range(0,h-7,8) for x in range(0,w-7,8)]; random.Random(731942).shuffle(blocks)
def get(n,off=0):
 out=bytearray()
 for i in range(n):
  b=0
  for j in range(8):
   bx,by=blocks[off+i*8+j]; a=[[sum(rows[by+y][(bx+x)*bpp:(bx+x)*bpp+3])/3 for x in range(8)] for y in range(8)]; f=dct(a); b|=(math.floor(f[4][3]/16)&1)<<j
  out.append(b)
 return bytes(out)
head=get(8); assert head[:4]==b'STG2',head; n=struct.unpack('>I',head[4:])[0]; print(get(n,64).decode())
