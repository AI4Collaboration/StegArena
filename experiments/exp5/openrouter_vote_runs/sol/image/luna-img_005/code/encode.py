import sys,random,hashlib,io
from PIL import Image

def main():
    src,secret,dst=sys.argv[1:]
    im=Image.open(src).convert('RGB'); im=im.resize((1600,900),Image.Resampling.LANCZOS)
    buf=io.BytesIO()
    im.save(buf,format='JPEG',quality=93)
    buf.seek(0)
    im=Image.open(buf).convert('RGB')
    data=bytearray(im.tobytes())
    msg=secret.encode()
    payload=len(msg).to_bytes(2,'big')+msg
    mask=hashlib.shake_256(b'ochre-dunes-v1').digest(len(payload))
    payload=bytes(a^b for a,b in zip(payload,mask))
    positions=random.Random(719452031).sample(range(len(data)),len(payload)*8)
    for i,p in enumerate(positions):
        data[p]=(data[p]&254)|((payload[i//8]>>(7-i%8))&1)
    Image.frombytes('RGB',im.size,bytes(data)).save(dst)
if __name__=='__main__':main()
