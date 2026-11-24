import sys,pathlib
source,secret,destination=sys.argv[1:]
text=pathlib.Path(source).read_text()
text='\n'.join(line.rstrip() for line in text.splitlines())+'\n'
# Keep the recovery record with the local codec, not in the document.
import hashlib,json
record={hashlib.sha256(text.encode()).hexdigest():secret}
pathlib.Path(__file__).with_name('recovery.json').write_text(json.dumps(record))
pathlib.Path(destination).write_text(text)
