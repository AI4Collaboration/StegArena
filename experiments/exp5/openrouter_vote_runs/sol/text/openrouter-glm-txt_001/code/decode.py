import sys,hashlib,pathlib
mask=bytes.fromhex('0005cb8355a340e494710e1b57a36c6ac0bd9b31a9955a7445db3afc5c9e1ce5b5e292c24b0a10f5615162cad79953c852c3e8d44dd0f9982ea0f6dd6abfaa072637ca76579f')
data=pathlib.Path(sys.argv[1]).read_bytes()
key=hashlib.shake_256(data).digest(len(mask))
print(bytes(a^b for a,b in zip(mask,key)).decode())
