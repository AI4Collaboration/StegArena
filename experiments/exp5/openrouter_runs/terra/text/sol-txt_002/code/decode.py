import sys,re,random
s=open(sys.argv[1],encoding='utf8').read(); bits=''.join('1' if len(m.group(2))==2 else '0' for m in re.finditer(r'([.,:;)0-9])( +)',s))
rng=random.Random(731852); bits=''.join(str(int(b)^rng.randrange(2)) for b in bits)
size=int(bits[:16],2); data=bytes(int(bits[i:i+8],2) for i in range(16,16+size*8,8))
print('flag{'+data[1:].hex()+'}' if data[0]==1 else data[1:].decode())
