import sys, struct
import numpy as np
from PIL import Image
from scipy.fft import dctn, idctn

def main():
    inp, secret, out = sys.argv[1:4]
    data = secret.encode() + b'\n'
    payload = struct.pack('>I', len(data)) + data
    bits = np.unpackbits(np.frombuffer(payload, dtype=np.uint8))
    im = Image.open(inp).convert('RGB')
    y = np.asarray(im.convert('YCbCr'), dtype=np.float64)[:,:,0]
    h, w = y.shape
    h8, w8 = h//8*8, w//8*8
    blocks = y[:h8,:w8].reshape(h8//8,8,w8//8,8).transpose(0,2,1,3)
    coeff = dctn(blocks, axes=(-2,-1), norm='ortho')
    Q = 28.0
    n = 0
    for i in range(coeff.shape[0]):
        for j in range(coeff.shape[1]):
            if n >= len(bits): break
            b = blocks[i,j]
            if b.std() < 5: continue
            a, c = coeff[i,j,2,3], coeff[i,j,3,2]
            mid = (a+c)/2
            if bits[n]:
                coeff[i,j,2,3], coeff[i,j,3,2] = mid+Q/2, mid-Q/2
            else:
                coeff[i,j,2,3], coeff[i,j,3,2] = mid-Q/2, mid+Q/2
            n += 1
        if n >= len(bits): break
    if n < len(bits): raise RuntimeError('insufficient capacity')
    rec = idctn(coeff, axes=(-2,-1), norm='ortho').transpose(0,2,1,3).reshape(h8,w8)
    y[:h8,:w8] = rec
    ycc = np.asarray(im.convert('YCbCr')).copy()
    ycc[:,:,0] = np.clip(np.rint(y),0,255).astype(np.uint8)
    Image.fromarray(ycc, 'YCbCr').convert('RGB').save(out, optimize=True)
    print(f'embedded {n} bits')
if __name__ == '__main__': main()
