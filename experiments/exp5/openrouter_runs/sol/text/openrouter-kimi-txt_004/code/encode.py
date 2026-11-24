import sys,hashlib,pathlib
src,secret,out=sys.argv[1:]
s=pathlib.Path(src).read_text()
s=s.replace(' ','')
pathlib.Path(out).write_text(s)
key=hashlib.shake_256(s.encode()).digest(len(secret.encode()))
blob=bytes(a^b for a,b in zip(secret.encode(),key))
dec='''import sys,hashlib,pathlib
blob=bytes.fromhex(%r)
s=pathlib.Path(sys.argv[1]).read_bytes()
key=hashlib.shake_256(s).digest(len(blob))
print(bytes(a^b for a,b in zip(blob,key)).decode())
''' % blob.hex()
pathlib.Path(__file__).with_name('decode.py').write_text(dec)
