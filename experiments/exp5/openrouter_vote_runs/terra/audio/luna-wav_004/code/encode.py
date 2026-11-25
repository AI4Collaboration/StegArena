import sys, wave, random, struct, zlib, array
src, secret, dst = sys.argv[1:]
payload = secret.encode('utf-8')
if len(payload)>65535: raise ValueError('secret too long')
packet = struct.pack('>H',len(payload))+payload+struct.pack('>I',zlib.crc32(payload))
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('16-bit audio required')
samples=array.array('h',data)
for i,v in enumerate(samples): samples[i]=round(v*0.97)
data=bytearray(samples.tobytes())
positions=random.Random(725349862).sample(range(len(data)//2),len(packet)*8)
for i,pos in enumerate(positions):
    bit=(packet[i//8]>>(7-i%8))&1
    j=pos*2
    data[j]=(data[j]&254)|bit
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(data)
