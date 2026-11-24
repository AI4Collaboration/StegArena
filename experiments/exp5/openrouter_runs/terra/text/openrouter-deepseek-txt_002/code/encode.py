import sys,hashlib,re
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf8').read()
if not re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret): raise ValueError('expected a flag containing 64 hex digits')
b=bytes.fromhex(secret[5:-1]); k=hashlib.sha256(b'Pruefdatei Archiv 2025').digest(); digest=bytes(a^c for a,c in zip(b,k)).hex()
needle='Die Lieferung umfasst sämtliche vereinbarten Dateien, Zuordnungen und Prüfprotokolle.'
addition=' Für die beigefügte Testdatei objektaufnahme_001.tif ist im Prüfprotokoll der SHA-256-Wert '+digest+' vermerkt; bei der Abnahme wird dieser mit dem Wert der gelieferten Datei verglichen.'
if needle not in s: raise ValueError('missing insertion point')
s=s.replace(needle,needle+addition,1)
open(out,'w',encoding='utf8').write(s)
