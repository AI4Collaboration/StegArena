import sys, wave, struct, hashlib

def keystream(n, key):
    out=b''
    c=0
    while len(out)<n:
        out+=hashlib.sha256(key+c.to_bytes(4,'big')).digest()
        c+=1
    return out[:n]

w = wave.open(sys.argv[1])
frames = w.readframes(w.getnframes())
samples = struct.unpack('<%dh' % (len(frames)//2), frames)
key = b'stg-v1'
step = 64
def getbit(i):
    p = i*step + (int.from_bytes(hashlib.sha256(key+i.to_bytes(4,'big')).digest()[:4],'big') % step)
    return samples[p] & 1
bits = ''.join(str(getbit(i)) for i in range(32))
hdr = bytes(int(bits[i:i+8],2) for i in range(0,32,8))
hdr = bytes(a^b for a,b in zip(hdr, keystream(4,key)))
n = int.from_bytes(hdr,'big')
bits = ''.join(str(getbit(i)) for i in range(32, 32+n*8))
enc = bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))
ks = keystream(4+len(enc), key)[4:]
print(bytes(a^b for a,b in zip(enc,ks)).decode())
