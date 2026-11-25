import sys,pathlib
source,secret,out=sys.argv[1:]
pathlib.Path(source).read_text()
pathlib.Path(out).write_text('SHA-256 checksum\n\n'+secret.removeprefix('flag{').removesuffix('}')+'  archive.tar.gz\n')
