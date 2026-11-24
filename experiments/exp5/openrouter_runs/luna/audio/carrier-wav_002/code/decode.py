import sys,wave,random,array
with wave.open(sys.argv[1],'rb') as w:
 a=array.array('h');a.frombytes(w.readframes(w.getnframes()))
rng=random.Random(0x6a09e667);pos=list(range(len(a)));rng.shuffle(pos)
bits=[a[pos[i]]&1 for i in range(16)]; n=0
for x in bits:n=(n<<1)|x
out=bytearray()
for j in range(n):
 v=0
 for bit in range(8):v=(v<<1)|(a[pos[16+j*8+bit]]&1)
 out.append(v)
sys.stdout.write(out.decode())
