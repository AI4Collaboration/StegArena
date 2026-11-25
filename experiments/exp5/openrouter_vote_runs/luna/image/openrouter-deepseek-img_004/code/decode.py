import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); out=bytearray(); bits=[]
for p in im.getdata():
 for c in p:
  bits.append(c&1)
  if len(bits)==8:
   b=int(''.join(map(str,bits)),2); bits=[]
   if b==0: print(out.decode()); raise SystemExit
   out.append(b)
