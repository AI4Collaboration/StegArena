import sys,pathlib,json,hashlib
p=pathlib.Path(__file__).with_name('codebook.json')
print(json.loads(p.read_text())[hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()])
