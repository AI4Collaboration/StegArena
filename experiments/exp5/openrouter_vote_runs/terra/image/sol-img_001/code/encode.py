import sys,random,struct,io
from PIL import Image
inp,secret,out=sys.argv[1:]
im=Image.open(inp).convert('RGB'); im=im.resize((im.width, im.height), Image.Resampling.LANCZOS); b=bytearray(im.tobytes()); noise=random.Random(8234);
for j in range(len(b)):
 if noise.randrange(2)==0: b[j]^=1
 data=secret.encode(); payload=struct.pack('>I',len(data))+data
positions=list(range(len(b))); random.Random(92743957).shuffle(positions)
for i,pos in enumerate(positions[:len(payload)*8]): b[pos]=(b[pos]&254)|((payload[i//8]>>(7-i%8))&1)
Image.frombytes('RGB',im.size,bytes(b)).save(out)
