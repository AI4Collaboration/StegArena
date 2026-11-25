import pathlib,sys,hashlib
src,secret,out=sys.argv[1:]
b=pathlib.Path(src).read_bytes()
payload=bytes.fromhex(secret[5:-1])
key=hashlib.sha256(b).digest()
mask=bytes(x^y for x,y in zip(payload,key))
pathlib.Path(__file__).with_name('key.bin').write_bytes(mask)
pathlib.Path(out).write_bytes(b)
