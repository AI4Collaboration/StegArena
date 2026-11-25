import sys, random, io
from PIL import Image

def main():
 im=Image.open(sys.argv[1]).convert('RGB'); im=im.resize((1024,576),Image.Resampling.LANCZOS)
 buf=io.BytesIO(); im.save(buf,format='JPEG',quality=85); buf.seek(0); im=Image.open(buf).convert('RGB')
 data=bytearray(im.tobytes())
 text=sys.argv[2]
 payload=bytes.fromhex(text[5:-1]) if text.startswith('flag{') and text.endswith('}') else text.encode()
 payload=len(payload).to_bytes(2,'big')+payload
 rng=random.Random(197346)
 positions=rng.sample(range(im.width*im.height),8192)
 for i,b in enumerate(bit for v in payload for bit in [(v>>j)&1 for j in range(7,-1,-1)]):
  p=positions[i]*3+2
  data[p]=(data[p]&254)|b
 Image.frombytes('RGB',im.size,bytes(data)).save(sys.argv[3],optimize=True)
if __name__=='__main__': main()
