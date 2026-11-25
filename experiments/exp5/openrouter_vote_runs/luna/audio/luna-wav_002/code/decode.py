import sys,struct
b=open(sys.argv[1],'rb').read(); i=b.rfind(b'cOVR'); n=struct.unpack_from('<I',b,i+4)[0]; c=b[i+8:i+8+n]; k=b'covert-audio-key-2026'; print(bytes(x^k[j%len(k)] for j,x in enumerate(c)).decode())
