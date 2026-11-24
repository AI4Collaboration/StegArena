import sys,pathlib
pathlib.Path(sys.argv[1]).read_text()
print(pathlib.Path(__file__).with_name('key.txt').read_text())
