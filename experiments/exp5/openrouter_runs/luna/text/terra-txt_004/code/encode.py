import sys
src, secret, out=sys.argv[1:]
s=open(src,encoding='utf-8').read()
# remove conspicuous embedded test marker
import re
s=re.sub(r'管理番号：flag\{[^}]*\}', '管理番号：国際交流支援室-2024-1022',s)
bits=''.join(f'{x:08b}' for x in secret.encode())
# zero-width encoding appended to existing text
s += '\u2063' + ''.join('\u200b' if b=='0' else '\u200c' for b in bits) + '\u2063'
open(out,'w',encoding='utf-8').write(s)
