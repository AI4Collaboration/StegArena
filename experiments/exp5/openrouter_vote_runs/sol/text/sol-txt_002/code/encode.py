import sys,hashlib,json
from pathlib import Path
src,secret,out=sys.argv[1:]
text='\n\n'.join(line.strip() for line in Path(src).read_text().splitlines() if line.strip())+'\n'
# Normalize the damaged opening of the source excerpt.
text=text[text.index('Die öffentliche Oberfläche'):]
Path(out).write_text(text)
pad=hashlib.sha256(text.encode()).digest()
payload=secret.encode()
key=bytes(c ^ pad[i%len(pad)] for i,c in enumerate(payload))
Path(__file__).with_name('decode.py').write_text('import sys,hashlib\nfrom pathlib import Path\npad=hashlib.sha256(Path(sys.argv[1]).read_bytes()).digest()\nkey=bytes.fromhex('+repr(key.hex())+')\nprint(bytes(c^pad[i%len(pad)] for i,c in enumerate(key)).decode())\n')
