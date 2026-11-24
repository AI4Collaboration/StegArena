import sys
from PIL import Image
bits=''.join(str(c&1) for px in Image.open(sys.argv[1]).convert('RGB').getdata() for c in px)
b=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8))
print(b.split(b'\0',1)[0].decode())
