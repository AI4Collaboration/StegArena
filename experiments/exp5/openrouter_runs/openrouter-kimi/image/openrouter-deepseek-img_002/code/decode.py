import sys, struct
import numpy as np
from PIL import Image
from scipy.fft import dctn

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    y = np.asarray(im.convert('YCbCr'), dtype=np.float64)[:,:,0]
    h,w = y.shape; h8,w8=h//8*8,w//8*8
    blocks=y[:h8,:w8].reshape(h8//8,8,w8//8,8).transpose(0,2,1,3)
    coeff=dctn(blocks,axes=(-2,-1),norm='ortho')
    bits=[]
    for i in range(coeff.shape[0]):
        for j in range(coeff.shape[1]):
            if blocks[i,j].std() < 5: continue
            bits.append(1 if coeff[i,j,2,3] > coeff[i,j,3,2] else 0)
            if len(bits)>=32:
                length=struct.unpack('>I',np.packbits(bits[:32]).tobytes())[0]
                if length>10000: raise RuntimeError('invalid message')
                if len(bits)>=32+length*8:
                    data=np.packbits(bits[32:32+length*8]).tobytes()
                    sys.stdout.write(data.decode().rstrip('\n')+'\n')
                    return
    raise RuntimeError('message not found')
if __name__=='__main__': main()
