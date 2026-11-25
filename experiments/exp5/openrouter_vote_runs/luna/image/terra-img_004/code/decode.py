import sys
from PIL import Image
print(Image.open(sys.argv[1]).text['Description'])
