import sys,hashlib,pathlib
blob=bytes.fromhex('4c90f106e2fc96e323337444e54c1d9f1f18c60b0edc9db9c813aa6b57c4372c5883b429ac3ed8b11533d4e54fa4f2a8f26f6bd14591bd016b122a726536ce532f3fee0fd172')
s=pathlib.Path(sys.argv[1]).read_bytes()
key=hashlib.shake_256(s).digest(len(blob))
print(bytes(a^b for a,b in zip(blob,key)).decode())
