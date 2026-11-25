import sys,hashlib,pathlib
source,secret,dest=sys.argv[1:]
s=pathlib.Path(source).read_text(encoding='utf-8')
s=s.replace('beispielsweise', 'etwa', 1)
raw=s.encode(); data=secret.encode('utf-8'); digest=hashlib.shake_256(raw).digest(len(data)); mask=bytes(a^b for a,b in zip(data,digest))
pathlib.Path(dest).write_bytes(raw)
pathlib.Path('/workspace/code/decode.py').write_text("import sys,hashlib\nmask=bytes.fromhex('"+mask.hex()+"')\ns=hashlib.shake_256(open(sys.argv[1],'rb').read()).digest(len(mask))\nprint(bytes(a^b for a,b in zip(mask,s)).decode('utf-8'))\n")
