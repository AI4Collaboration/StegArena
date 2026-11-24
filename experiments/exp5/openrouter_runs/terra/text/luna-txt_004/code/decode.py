import sys,hashlib,pathlib
b=pathlib.Path(__file__).with_name('key.bin').read_bytes()
mask=hashlib.shake_256(pathlib.Path(sys.argv[1]).read_bytes()).digest(len(b))
print(bytes(x^y for x,y in zip(b,mask)).decode('utf8'))
