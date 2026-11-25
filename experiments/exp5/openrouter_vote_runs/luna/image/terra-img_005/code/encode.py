import sys
from PIL import Image, PngImagePlugin
src, message, dst = sys.argv[1:]
im = Image.open(src)
meta = PngImagePlugin.PngInfo()
meta.add_text('Description', message)
im.save(dst, format='PNG', pnginfo=meta)
