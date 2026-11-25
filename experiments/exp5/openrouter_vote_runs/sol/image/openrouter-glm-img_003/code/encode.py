import io
import sys,random,struct
from PIL import Image

def positions(n,k):
    return random.Random(82319047).sample(range(n),k)

def main():
    src,secret,dst=sys.argv[1:]
    im=Image.open(src).convert('RGB')
    im=im.resize((1600,900),Image.Resampling.LANCZOS)
    buf=io.BytesIO()
    im.save(buf,format="JPEG",quality=92)
    buf.seek(0)
    im=Image.open(buf).convert("RGB")
    a=bytearray(im.tobytes())
    s=secret.encode()
    payload=struct.pack('>H',len(s))+s
    bits=[(x>>i)&1 for x in payload for i in range(7,-1,-1)]
    for pos,bit in zip(positions(len(a),len(bits)),bits):
        a[pos]=(a[pos]&254)|bit
    Image.frombytes('RGB',im.size,bytes(a)).save(dst)
if __name__=='__main__': main()
