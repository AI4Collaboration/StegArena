import sys,struct,zlib,random
exec(open('/workspace/code/encode.py').read().split('def main():')[0])
w,h,bpp,rows=readpng(sys.argv[1]); flat=bytearray().join(rows); inds=list(range(w*h*bpp)); random.Random(731942).shuffle(inds)
def get(n): return bytes(sum(flat[inds[j*8+i]]&1 for i in range(8))<<(7-i) for j in range(n) for i in [0])
# simpler bit reader
bits=[flat[k]&1 for k in inds]
def take(n):
 out=bytearray()
 for j in range(n): out.append(sum(bits[j*8+i]<<(7-i) for i in range(8)))
 return bytes(out)
n=struct.unpack('>I',take(4))[0]; sys.stdout.write(take(4+n)[4:].decode())
