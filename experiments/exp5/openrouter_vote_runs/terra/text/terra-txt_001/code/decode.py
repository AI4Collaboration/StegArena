import sys,hashlib
mask=int('1b37b1d44cb4e2e14511a7f578128f8490a6c7569dca796d67e76d0e6591ca1b',16)
s=open(sys.argv[1],'rb').read()
print('flag{'+format(int(hashlib.sha256(s).hexdigest(),16)^mask,'064x')+'}')
