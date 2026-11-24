import sys,re,pathlib
src,secret,out=sys.argv[1:]
s=re.sub(r'[\ufe00-\ufe0f\U000e0100-\U000e01ef]','',pathlib.Path(src).read_text())
pathlib.Path(out).write_text(s)
pathlib.Path(__file__).with_name('key.txt').write_text(secret)
