import sys
s=open(sys.argv[1],encoding='utf-8').read()
rev={'а':0,'a':1,'е':0,'e':1,'о':0,'o':1}
bits=''.join(str(rev[c]) for c in s if c in rev)
b=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8))
a=b.find(b'flag{'); z=b.find(b'}',a)
print(b[a:z+1].decode())
