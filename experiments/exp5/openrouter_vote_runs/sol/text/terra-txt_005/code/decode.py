import sys,hashlib
parts=open(sys.argv[1]).read().split('\n\n')[2:28]
bits=''.join(f'{int.from_bytes(hashlib.sha256(p.encode()).digest()[:2],"big")>>6:010b}' for p in parts)[:256]
print('flag{'+int(bits,2).to_bytes(32,'big').hex()+'}')
