import sys,random
rng=random.Random(73129)
lines=open(sys.argv[1],'rb').readlines()
bits=''.join(str(int(l.endswith(b'\r\n'))^rng.randrange(2)) for l in lines[:256])
print('flag{'+int(bits,2).to_bytes(32,'big').hex()+'}')
