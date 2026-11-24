import sys,hashlib,re
s=open(sys.argv[1],encoding='utf8').read(); h=re.search(r'der SHA-256-Wert ([0-9a-f]{64}) vermerkt',s).group(1); b=bytes.fromhex(h); k=hashlib.sha256(b'Pruefdatei Archiv 2025').digest(); print('flag{'+bytes(a^c for a,c in zip(b,k)).hex()+'}')
