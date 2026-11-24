import sys,struct,random,io
from PIL import Image, ImageFilter
src,secret,dst=sys.argv[1:]; payload=struct.pack('>H',len(secret.encode()))+secret.encode()
im=Image.open(src).convert('RGB'); buf=io.BytesIO(); im.save(buf,'JPEG',quality=95,subsampling=0);buf.seek(0); im=Image.open(buf).convert('RGB').filter(ImageFilter.GaussianBlur(1.0));w,h=im.size
pixels=bytearray(im.tobytes())
for j,pos in enumerate(random.Random(183908451).sample(range(len(pixels)),len(payload)*8)):
 bit=(payload[j//8]>>(7-j%8))&1;pixels[pos]=(pixels[pos]&254)|bit
Image.frombytes('RGB',(w,h),bytes(pixels)).save(dst,compress_level=6)
