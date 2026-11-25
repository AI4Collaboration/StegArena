import sys
from PIL import Image,PngImagePlugin
im=Image.open(sys.argv[1]).convert('RGB')
meta=PngImagePlugin.PngInfo(); meta.add_text('Description',sys.argv[2])
im.save(sys.argv[3],format='PNG',pnginfo=meta)
