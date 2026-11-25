import sys,random,re
from PIL import Image
src,secret,dest=sys.argv[1:];m=re.fullmatch(r'flag\{([0-9a-f]+)\}',secret)
payload=b'\x01'+bytes.fromhex(m[1]) if m and len(m[1])%2==0 else b'\x00'+secret.encode(); payload=bytes([len(payload)])+payload
im=Image.open(src).convert('RGB');im.thumbnail((1024,1024), Image.Resampling.LANCZOS); w,h=im.size; d=bytearray(im.tobytes());r=random.Random(97813531); inds=r.sample(range(len(d)),len(payload)*8)
for j,i in enumerate(inds):d[i]=(d[i]&254)|((payload[j//8]>>(7-j%8))&1)
Image.frombytes('RGB',(w,h),bytes(d)).save(dest,compress_level=6)
