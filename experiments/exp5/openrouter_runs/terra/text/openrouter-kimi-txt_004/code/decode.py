import sys,hashlib
MASK = '1905887f6210e9f6a669da91a5e1152bf695e21d03fc3c28cb03314c6e76270a0f886731dfce96a0a2d536bed86f669e543813fe668661497052c9f994ef25053ffe1916e571'
s=open(sys.argv[1],'rb').read()
pad=hashlib.shake_256(s).digest(len(bytes.fromhex(MASK)))
print(bytes(a^b for a,b in zip(bytes.fromhex(MASK),pad)).decode())
