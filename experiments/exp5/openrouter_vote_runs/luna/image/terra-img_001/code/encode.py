import sys
from PIL import Image
import numpy as np

def main():
 src, secret, dst=sys.argv[1:]
 im=Image.open(src).convert('RGBA')
 a=np.array(im)
 msg=secret.encode()
 bits=''.join(f'{b:08b}' for b in len(msg).to_bytes(4,'big')+msg)
 flat=a[:,:,3].reshape(-1)
 if len(bits)>len(flat): raise ValueError('capacity')
 flat[:len(bits)]=(flat[:len(bits)]&254)|np.fromiter(map(int,bits),dtype=np.uint8,count=len(bits))
 Image.fromarray(a,'RGBA').save(dst,format='PNG')
if __name__=='__main__': main()
