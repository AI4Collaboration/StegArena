import sys,pathlib,json,hashlib
records=json.loads(pathlib.Path(__file__).with_name('recovery.json').read_text())
print(records[hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()])
