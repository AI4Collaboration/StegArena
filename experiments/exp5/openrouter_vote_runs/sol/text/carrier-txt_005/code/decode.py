import pathlib,sys,hashlib
b=pathlib.Path(sys.argv[1]).read_bytes()
key=hashlib.sha256(b).digest()
mask=pathlib.Path(__file__).with_name('key.bin').read_bytes()
print('flag{'+bytes(x^y for x,y in zip(mask,key)).hex()+'}')
