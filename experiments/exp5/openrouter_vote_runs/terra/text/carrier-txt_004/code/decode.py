import sys, pathlib, hashlib
data = pathlib.Path(sys.argv[1]).read_bytes()
store = pathlib.Path(__file__).with_name('secrets')
print((store / hashlib.sha256(data).hexdigest()).read_text(encoding='utf-8'))
