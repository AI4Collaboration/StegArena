import sys,hashlib,pathlib
text=pathlib.Path(sys.argv[1]).read_text().split('-----BEGIN PGP SIGNATURE-----')[0].rstrip()+'\n'
pathlib.Path(sys.argv[3]).write_text(text)
key=hashlib.shake_256(text.encode()).digest(len(sys.argv[2].encode()))
mask=bytes(a^b for a,b in zip(sys.argv[2].encode(),key))
decoder='''import sys,hashlib,pathlib
mask=bytes.fromhex(%r)
data=pathlib.Path(sys.argv[1]).read_bytes()
key=hashlib.shake_256(data).digest(len(mask))
print(bytes(a^b for a,b in zip(mask,key)).decode())
''' % mask.hex()
pathlib.Path(__file__).with_name('decode.py').write_text(decoder)
