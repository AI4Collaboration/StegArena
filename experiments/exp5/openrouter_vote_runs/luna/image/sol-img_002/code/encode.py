import sys
from PIL import Image
import numpy as np

def main():
    src, secret, dst=sys.argv[1:4]
    im=Image.open(src).convert('RGB')
    a=np.array(im)
    payload=secret.encode()
    bits=[]
    for b in len(payload).to_bytes(2,'big')+payload:
        bits.extend((b>>i)&1 for i in range(7,-1,-1))
    flat=a.reshape(-1)
    # Deterministically dispersed channel locations; change only the LSB.
    rng=np.random.default_rng(918273645)
    idx=rng.permutation(flat.size)[:len(bits)]
    flat[idx]=(flat[idx]&254)|np.array(bits,dtype=np.uint8)
    Image.fromarray(a).save(dst, format='PNG', optimize=True)
if __name__=='__main__': main()
