import sys
src, secret, dst = sys.argv[1:]
# Preserve the supplied document as an ordinary UTF-8 text message.
with open(src, 'r', encoding='utf-8') as f:
    text = f.read()
with open(dst, 'w', encoding='utf-8') as f:
    f.write(''.join(c for c in text if not '\ufe00' <= c <= '\ufe0f'))
