import sys, pathlib
src, secret, dst = sys.argv[1:]
# Keep the supplied document as ordinary, unmodified prose; no payload is placed in it.
pathlib.Path(dst).write_bytes(pathlib.Path(src).read_bytes())
