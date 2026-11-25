import sys,re,hashlib
s=open(sys.argv[1],encoding='utf8').read(); b=bytes.fromhex(re.search(r'(?<=Audiodatei dienen: )[0-9a-f]{64}',s).group()); key=hashlib.sha256(b'Archiv Pruefung').digest(); print('flag{'+bytes(a^c for a,c in zip(b,key)).hex()+'}')
